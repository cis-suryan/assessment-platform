from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages

from .forms import (
    CampaignStep1Form,
    CampaignStep2Form,
    CandidateUploadForm,
)
from .models import HiringCampaign, CampaignAssessment, CampaignCandidate
from django.shortcuts import render, redirect, get_object_or_404
from assessments.models import Assessment

import pandas as pd
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
# hiring/views.py additions
from django.views import View
from django.views.generic import TemplateView
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.utils import timezone
from django.urls import reverse

from .models import CampaignCandidate, CampaignAssessment, CandidateResponse, HiringCampaign
# assessment models are in assessments app:
from assessments.models import Assessment, AssessmentQuestion, AssessmentOption


class CampaignWizardStep1(View):
    template_name = "hiring/wizard_step1.html"

    def get(self, request):
        form = CampaignStep1Form()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = CampaignStep1Form(request.POST)
        if form.is_valid():
            data = form.cleaned_data

            request.session["campaign_wizard"] = {
                "title": data["title"],
                "description": data["description"],
                "start_date": str(data["start_date"]) if data["start_date"] else None,
                "end_date": str(data["end_date"]) if data["end_date"] else None,
            }
            return redirect("hiring:create-step2")

        return render(request, self.template_name, {"form": form})


class CampaignWizardStep2(View):
    template_name = "hiring/wizard_step2.html"

    def get(self, request):
        # Step 1 must be completed
        if "campaign_wizard" not in request.session:
            return redirect("hiring:create-step1")

        assessments = Assessment.objects.all()

        return render(request, self.template_name, {
            "assessments": assessments
        })

    def post(self, request):
        assessment_id = request.POST.get("assessment_id")

        if not assessment_id:
            assessments = Assessment.objects.all()
            return render(request, self.template_name, {
                "assessments": assessments,
                "error": "Please select an assessment."
            })

        # Validate assessment exists
        assessment = get_object_or_404(Assessment, id=assessment_id)

        # Save selected assessment in session
        request.session["campaign_assessment"] = {
            "assessment_id": assessment.id,
            "title": assessment.title
        }

        return redirect("hiring:create-step3")


class CampaignWizardStep3(View):
    template_name = "hiring/wizard_step3.html"

    def get(self, request):
        if "campaign_wizard" not in request.session:
            return redirect("hiring:create-step1")

        form = CandidateUploadForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = CandidateUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES["excel_file"]
            df = pd.read_excel(file)

            request.session["candidate_upload"] = df.to_dict(orient="records")
            return redirect("hiring:create-complete")

        return render(request, self.template_name, {"form": form})


class CampaignWizardComplete(View):
    template_name = "hiring/wizard_complete.html"

    def get(self, request):
        if "campaign_wizard" not in request.session:  
            return redirect("hiring:create-step1")

        return render(request, self.template_name)

    def post(self, request):
        # STEP 1 — CREATE CAMPAIGN
        step1 = request.session["campaign_wizard"]
        import datetime

        start_date = datetime.date.fromisoformat(step1["start_date"]) if step1["start_date"] else None
        end_date = datetime.date.fromisoformat(step1["end_date"]) if step1["end_date"] else None


        campaign = HiringCampaign.objects.create(
            title=step1["title"],
            description=step1["description"],
            start_date=start_date,
            end_date=end_date,
            created_by=request.user
        )

        # STEP 2 — ASSIGN ASSESSMENT
        step2 = request.session["campaign_assessment"]
        assessments = Assessment.objects.get(id=step2["assessment_id"])
        CampaignAssessment.objects.create(
            campaign=campaign,
            quiz=assessments,
            # duration_minutes=step2["duration_minutes"],
            # passing_score=step2["passing_score"],
            # shuffle_questions=step2["shuffle_questions"],
        )

        # STEP 3 — ADD CANDIDATES
        candidates = request.session["candidate_upload"]
        from django.contrib.auth import get_user_model
        from django.utils.crypto import get_random_string

        User = get_user_model()

        for row in candidates:  
            name = row.get("Name")
            email = row.get("Email")
            phone = row.get("Phone", "")

            if not email or not name:
                continue

            # check if a user already exists
            user = User.objects.filter(username=email).first()

            if user:
                # Use existing user
                password = None   # no new password created

            else:
                # Create new user
                password = get_random_string(10)
                user = User.objects.create_user(
                    username=email,
                    first_name=name,
                    email=email,
                    role="candidate"
                )
                user.set_password(password)
                user.save()

            # Create or link campaign candidate
            CampaignCandidate.objects.create(
                campaign=campaign,
                name=name,
                email=email,
                phone=phone,
                user=user,
                generated_password=password or "",  # store only if new
            )


        # CLEAR SESSION
        del request.session["campaign_wizard"]
        del request.session["campaign_assessment"]
        del request.session["candidate_upload"]

        messages.success(request, "Hiring Campaign created successfully!")
        return redirect("user:hr-dashboard")





from django.http import HttpResponse
import openpyxl
from openpyxl.workbook import Workbook


class SampleExcelDownloadView(View):
    def get(self, request):
        wb = Workbook()
        ws = wb.active
        ws.title = "Candidates"

        ws.append(["Name", "Email", "Phone"])

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = 'attachment; filename="sample_candidates.xlsx"'

        wb.save(response)
        return response


class CandidateExcelUploadView(View):
    def get(self, request):
        return render(request, "hiring/upload_excel.html")
    

class StartTestView(LoginRequiredMixin, View):
    def get(self, request, cc_id):
        cc = get_object_or_404(CampaignCandidate, id=cc_id, email=request.user.email)

        # fetch assessment
        assessment = cc.campaign.assessment.first().quiz  # using quizzes OR assessment model

        # get first question
        first_q = assessment.questions.first()

        return redirect("candidate:take-question", cc_id=cc_id, qid=first_q.id)



class StartTestView(LoginRequiredMixin, View):
    def get(self, request, cc_id):
        # ensure candidate owns this assignment
        cc = get_object_or_404(CampaignCandidate, pk=cc_id, email=request.user.email)

        # do not allow starting if already completed (status field name may vary)
        if getattr(cc, "status", "").lower() == "completed":
            messages.info(request, "You already completed this test.")
            return redirect("user:candidate-dashboard")

        # locate assessment: assume CampaignAssessment model links campaign -> assessment (field may be 'assessment' or 'quiz')
        ca = CampaignAssessment.objects.filter(campaign=cc.campaign).first()
        if not ca:
            messages.error(request, "No assessment linked to this campaign.")
            return redirect("user:candidate-dashboard")

        assessment = getattr(ca, "assessment", None) or getattr(ca, "quiz", None)
        if not assessment:
            messages.error(request, "Assessment config error. Contact admin.")
            return redirect("user:candidate-dashboard")

        # get questions list and redirect to qno=1
        total = assessment.questions.count()
        if total == 0:
            messages.error(request, "This assessment has no questions.")
            return redirect("user:candidate-dashboard")

        return redirect('hiring:candidate-take-question', cc_id=cc.id, qno=1)


class TakeQuestionView(LoginRequiredMixin, TemplateView):
    template_name = "hiring/candidate_take_question.html"

    def get_campaign_assessment(self, cc):
        ca = CampaignAssessment.objects.filter(campaign=cc.campaign).first()
        return getattr(ca, "assessment", None) or getattr(ca, "quiz", None)

    def get(self, request, cc_id, qno):
        cc = get_object_or_404(CampaignCandidate, pk=cc_id, email=request.user.email)
        assessment = self.get_campaign_assessment(cc)
        questions = list(assessment.questions.all())
        total = len(questions)
        qno = int(qno)
        if qno < 1: qno = 1
        if qno > total: qno = total
        question = questions[qno - 1]

        # ensure a candidate response object exists for this question (but don't set selection)
        resp, _ = CandidateResponse.objects.get_or_create(
            candidate=cc,
            campaign=cc.campaign,
            question=question
        )

        # build attempted + marked maps
        attempted_map = {}
        marked_map = {}
        for idx, q in enumerate(questions, start=1):
            r = CandidateResponse.objects.filter(
                candidate=cc, campaign=cc.campaign, question=q
            ).first()
            attempted_map[idx] = bool(r and r.selected_option)
            marked_map[idx] = bool(r and r.marked_for_review)

        # timer: optional per CampaignAssessment or Assessment.duration_minutes
        duration_minutes = getattr(assessment, "duration_minutes", None) or 30
        # store remaining in session key so auto-submit works across pages
        timer_key = f"exam_timer_{cc.id}"
        if timer_key not in request.session:
            request.session[timer_key] = duration_minutes * 60  # seconds
        timer_seconds = request.session.get(timer_key)

        resp = CandidateResponse.objects.filter(candidate=cc, campaign=cc.campaign, question=question).first()

        numbers = list(range(1, total+1))
        print(resp.marked_for_review)

        return self.render_to_response({
            "cc": cc,
            "assessment": assessment,
            "question": question,
            "qno": qno,
            "total": total,
            "attempted_map": attempted_map,
            "marked_map": marked_map,
            "timer_seconds": timer_seconds,
            "candidate_response": resp,
            "numbers": numbers,
        })



    def post(self, request, cc_id, qno):
        cc = get_object_or_404(CampaignCandidate, pk=cc_id, email=request.user.email)
        assessment = self.get_campaign_assessment(cc)
        questions = list(assessment.questions.all())
        total = len(questions)
        qno = int(qno)
        question = questions[qno - 1]

        # update timer in session if passed
        timer_key = f"exam_timer_{cc.id}"
        remaining = request.POST.get("remaining_seconds")
        if remaining is not None:
            try:
                request.session[timer_key] = int(remaining)
            except:
                pass

        # get or create response row
        resp, _ = CandidateResponse.objects.get_or_create(
            candidate=cc,
            campaign=cc.campaign,
            question=question
        )

        # Save selected option if provided
        choice_id = request.POST.get("choice")
        if choice_id:
            try:
                resp.selected_option = AssessmentOption.objects.get(pk=int(choice_id))
            except AssessmentOption.DoesNotExist:
                resp.selected_option = None
        else:
            # If no choice passed, keep as None (Clear action handles)
            resp.selected_option = None

        # Handle mark / clear / navigation
        if "mark" in request.POST:
            resp.marked_for_review = not resp.marked_for_review
            resp.save()
            return redirect('hiring:candidate-take-question', cc_id=cc_id, qno=qno)

        if "clear" in request.POST:
            resp.selected_option = None
            resp.marked_for_review = False
            resp.save()
            return redirect('hiring:candidate-take-question', cc_id=cc_id, qno=qno)

        # Save answer
        resp.save()

        # navigation
        if "next" in request.POST:
            nxt = qno + 1 if qno < total else total
            return redirect('hiring:candidate-take-question', cc_id=cc_id, qno=nxt)

        if "prev" in request.POST:
            prv = qno - 1 if qno > 1 else 1
            return redirect('hiring:candidate-take-question', cc_id=cc_id, qno=prv)

        if "jump_to" in request.POST:
            try:
                jump_to = int(request.POST.get("jump_to"))
                if 1 <= jump_to <= total:
                    return redirect('hiring:candidate-take-question', cc_id=cc_id, qno=jump_to)
            except:
                pass

        # default reload
        return redirect('hiring:candidate-take-question', cc_id=cc_id, qno=qno)


class SubmitTestView(LoginRequiredMixin, View):
    def post(self, request, cc_id):
        cc = get_object_or_404(CampaignCandidate, pk=cc_id, email=request.user.email)
        # compute score
        ca = CampaignAssessment.objects.filter(campaign=cc.campaign).first()
        assessment = getattr(ca, "assessment", None) or getattr(ca, "quiz", None)
        questions = assessment.questions.all()
        total = questions.count()
        correct = 0

        for q in questions:
            r = CandidateResponse.objects.filter(candidate=cc, campaign=cc.campaign, question=q).first()
            if r and r.selected_option and getattr(r.selected_option, "is_correct", False):
                correct += 1

        score = (correct / total * 100) if total else 0

        # mark campaign candidate completed
        cc.status = "completed"
        cc.score = score if hasattr(cc, "score") else None
        cc.completed_at = timezone.now()
        cc.save()

        # clear timer from session
        timer_key = f"exam_timer_{cc.id}"
        if timer_key in request.session:
            del request.session[timer_key]

        messages.success(request, "Your test has been submitted. Thank you!")
        return redirect('hiring:candidate-complete', cc_id=cc.id)


class TestCompleteView(LoginRequiredMixin, TemplateView):
    template_name = "hiring/candidate_complete.html"

    def get(self, request, cc_id):
        cc = get_object_or_404(CampaignCandidate, pk=cc_id, email=request.user.email)
        return render(request, self.template_name, {"cc": cc})



from django.views.generic import DetailView
from .models import HiringCampaign, CampaignCandidate

class CampaignDetailView(LoginRequiredMixin, DetailView):
    model = HiringCampaign
    template_name = "hiring/campaign_detail.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        campaign = self.get_object()
        candidates = CampaignCandidate.objects.filter(campaign=campaign)

        ctx["candidates"] = candidates
        return ctx


from django.views.generic import TemplateView
from django.shortcuts import get_object_or_404
from django.utils import timezone

class CandidateResultDetailView(LoginRequiredMixin, TemplateView):
    template_name = "hiring/candidate_result.html"

    def get(self, request, campaign_id, cc_id):
        cc = get_object_or_404(CampaignCandidate, pk=cc_id, campaign_id=campaign_id)

        # get CampaignAssessment (could be quiz or assessment)
        ca = CampaignAssessment.objects.filter(campaign=cc.campaign).first()
        assessment_obj = getattr(ca, "assessment", None) or getattr(ca, "quiz", None)

        # questions queryset
        questions = list(assessment_obj.questions.all())

        # fetch all responses for this campaign candidate (use whatever you used before)
        # your working code used candidate=cc — keep that if your CandidateResponse points to CampaignCandidate
        responses_qs = CandidateResponse.objects.filter(candidate=cc, campaign=cc.campaign).select_related('selected_option')

        # map question_id -> response
        responses = {r.question_id: r for r in responses_qs}

        # Build lightweight rows for template (avoid complex lookups in template)
        question_rows = []
        correct_count = 0
        attempted_count = 0
        marked_count = 0

        for q in questions:
            resp = responses.get(q.id)  # may be None
            # determine correct option text (safe)
            correct_opt = q.options.filter(is_correct=True).first()
            correct_text = correct_opt.text if correct_opt else "N/A"
            # candidate selected text (safe)
            selected_opt = getattr(resp, "selected_option", None)
            selected_text = selected_opt.text if selected_opt else None

            is_correct = False
            if selected_opt and getattr(selected_opt, "is_correct", False):
                is_correct = True

            if selected_opt:
                attempted_count += 1
            if resp and getattr(resp, "marked_for_review", False):
                marked_count += 1
            if is_correct:
                correct_count += 1

            question_rows.append({
                "question": q,
                "response": resp,
                "selected_option": selected_opt,
                "selected_text": selected_text,
                "correct_text": correct_text,
                "is_correct": is_correct,
            })

        total = len(questions)
        incorrect_count = attempted_count - correct_count
        score_percent = round((correct_count / total * 100) if total else 0, 2)

        # determine pass — read passing_score if available on assessment_obj
        passing_score = getattr(assessment_obj, "passing_score", None)
        passed = None
        if passing_score is not None:
            passed = score_percent >= passing_score

        context = {
            "cc": cc,
            "assessment": assessment_obj,
            "question_rows": question_rows,
            "total": total,
            "attempted": attempted_count,
            "correct": correct_count,
            "incorrect": incorrect_count,
            "marked": marked_count,
            "score_percent": score_percent,
            "passed": passed,
        }
        return self.render_to_response(context)



import openpyxl
from openpyxl.styles import Font, Alignment
from django.http import HttpResponse
from django.views import View


class ExportCampaignExcelView(LoginRequiredMixin, View):

    def get(self, request, campaign_id):

        campaign = get_object_or_404(HiringCampaign, pk=campaign_id)
        candidates = CampaignCandidate.objects.filter(campaign=campaign)

        # Get assessment
        ca = CampaignAssessment.objects.filter(campaign=campaign).first()
        assessment = getattr(ca, "assessment", None) or getattr(ca, "quiz", None)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Campaign Results"

        # HEADER
        headers = [
            "Candidate Name",
            "Email",
            "Phone",
            "Status",
            "Score (%)",
            "Pass/Fail",
            "Completed At",
        ]
        ws.append(headers)

        # Bold header
        for col in range(1, len(headers) + 1):
            ws.cell(row=1, column=col).font = Font(bold=True)

        # Fill rows
        for c in candidates:
            ws.append([
                c.name,
                c.email,
                c.phone or "",
                c.status.capitalize(),
                c.score if c.score is not None else "",
                "Passed" if c.is_passed else "Failed",
                c.completed_at.strftime("%Y-%m-%d %H:%M") if c.completed_at else "",
            ])

        # Auto column widths
        for column_cells in ws.columns:
            max_length = 0
            col = column_cells[0].column_letter
            for cell in column_cells:
                try:
                    max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
            ws.column_dimensions[col].width = max_length + 3

        # Download response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        filename = f"campaign_{campaign.id}_results.xlsx"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'

        wb.save(response)
        return response



class CandidateInstructionView(LoginRequiredMixin, TemplateView):
    template_name = "hiring/candidate_instructions.html"

    def get(self, request, cc_id):
        cc = get_object_or_404(CampaignCandidate, pk=cc_id, user=request.user)
        ca = CampaignAssessment.objects.filter(campaign=cc.campaign).first()

        assessment = getattr(ca, "assessment", None) or getattr(ca, "quiz", None)

        duration = getattr(assessment, "duration_minutes", 30)

        return self.render_to_response({
            "cc": cc,
            "assessment": assessment,
            "duration": duration
        })
