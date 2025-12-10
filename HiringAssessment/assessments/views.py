from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView, View
from django.urls import reverse_lazy
from .models import Assessment
from django.contrib.auth.mixins import LoginRequiredMixin
from django.forms import modelformset_factory
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages

from .models import Assessment, AssessmentQuestion, AssessmentOption
from .forms import AssessmentQuestionForm, AssessmentOptionForm
OptionFormSet = modelformset_factory(
    AssessmentOption,
    form=AssessmentOptionForm,
    extra=4,
    can_delete=True
)



class AssessmentListView(LoginRequiredMixin, ListView):
    model = Assessment
    template_name = "assessments/list.html"

    def get_queryset(self):
        return Assessment.objects.filter(created_by=self.request.user)

class AssessmentCreateView(LoginRequiredMixin, CreateView):
    model = Assessment
    fields = ["title", "description", "duration_minutes", "shuffle_questions", "passing_score"]
    template_name = "assessments/create.html"
    success_url = reverse_lazy("assessments:list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class AssessmentUpdateView(LoginRequiredMixin, UpdateView):
    model = Assessment
    fields = ["title", "description"]
    template_name = "assessments/edit.html"
    success_url = reverse_lazy("assessments:list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        assessment = self.object

        # Fetch all questions linked to this assessment
        context["questions"] = assessment.questions.all()

        return context


class AssessmentDeleteView(DeleteView):
    model = Assessment
    template_name = "assessments/delete_confirm.html"
    success_url = reverse_lazy("assessments:list")


# class AssessmentBuilderView(TemplateView):
#     template_name = "assessments/builder.html"


class AssessmentAddQuestionView(LoginRequiredMixin, View):
    template_name = "assessments/question_add.html"

    def get(self, request, pk):
        assessment = get_object_or_404(Assessment, pk=pk, created_by=request.user)

        OptionFormSet = modelformset_factory(
            AssessmentOption,
            form=AssessmentOptionForm,
            extra=4,
            can_delete=False
        )

        return render(request, self.template_name, {
            "assessment": assessment,
            "question_form": AssessmentQuestionForm(),
            "option_formset": OptionFormSet(queryset=AssessmentOption.objects.none())
        })

    def post(self, request, pk):
        assessment = get_object_or_404(Assessment, pk=pk, created_by=request.user)

        OptionFormSet = modelformset_factory(
            AssessmentOption,
            form=AssessmentOptionForm,
            extra=4,
            can_delete=False
        )

        question_form = AssessmentQuestionForm(request.POST)
        option_formset = OptionFormSet(request.POST)

        if question_form.is_valid() and option_formset.is_valid():
            question = question_form.save(commit=False)
            question.assessment = assessment
            question.save()

            for form in option_formset:
                opt = form.save(commit=False)
                opt.question = question
                opt.save()

            messages.success(request, "Question added successfully!")
            return redirect("assessments:edit", pk=pk)

        return render(request, self.template_name, {
            "assessment": assessment,
            "question_form": question_form,
            "option_formset": option_formset
        })

class AssessmentQuestionUpdateView(LoginRequiredMixin, TemplateView):
    template_name = "assessments/edit_question.html"

    def get(self, request, question_id):
        question = get_object_or_404(AssessmentQuestion, pk=question_id, assessment__created_by=request.user)

        question_form = AssessmentQuestionForm(instance=question)
        option_formset = OptionFormSet(queryset=question.options.all())

        return render(request, self.template_name, {
            "question": question,
            "question_form": question_form,
            "option_formset": option_formset
        })

    def post(self, request, question_id):
        question = get_object_or_404(AssessmentQuestion, pk=question_id, assessment__created_by=request.user)

        question_form = AssessmentQuestionForm(request.POST, instance=question)
        option_formset = OptionFormSet(request.POST, queryset=question.options.all())

        if question_form.is_valid() and option_formset.is_valid():
            question_form.save()
            option_formset.save()

            messages.success(request, "Question updated successfully!")
            return redirect("assessments:edit", question.assessment.id)

        return render(request, self.template_name, {
            "question": question,
            "question_form": question_form,
            "option_formset": option_formset
        })


class AssessmentQuestionDeleteView(LoginRequiredMixin, DeleteView):
    model = AssessmentQuestion
    template_name = "assessments/delete_question.html"

    def get_success_url(self):
        return reverse_lazy("assessments:edit", kwargs={"pk": self.object.assessment.id})

# class AssessmentBuilderView(LoginRequiredMixin, TemplateView):
#     template_name = "assessments/builder.html"

#     def get(self, request, pk):
#         assessment = get_object_or_404(Assessment, pk=pk, created_by=request.user)
#         questions = assessment.questions.all()

#         return render(request, self.template_name, {
#             "assessment": assessment,
#             "questions": questions,
#         })



class AssessmentDeleteQuestionView(LoginRequiredMixin, View):
    def post(self, request, question_id):
        question = get_object_or_404(AssessmentQuestion, pk=question_id)
        assessment_id = question.assessment.id
        question.delete()
        messages.success(request, "Question deleted.")
        return redirect("assessments:edit", pk=assessment_id)




class AssessmentEditQuestionView(LoginRequiredMixin, View):
    template_name = "assessments/question_edit.html"

    def get(self, request, question_id):
        question = get_object_or_404(AssessmentQuestion, pk=question_id)

        OptionFormSet = modelformset_factory(
            AssessmentOption,
            form=AssessmentOptionForm,
            extra=0,
            can_delete=True
        )

        return render(request, self.template_name, {
            "question": question,
            "question_form": AssessmentQuestionForm(instance=question),
            "option_formset": OptionFormSet(queryset=question.options.all())
        })

    def post(self, request, question_id):
        question = get_object_or_404(AssessmentQuestion, pk=question_id)

        OptionFormSet = modelformset_factory(
            AssessmentOption,
            form=AssessmentOptionForm,
            extra=0,
            can_delete=True
        )

        question_form = AssessmentQuestionForm(request.POST, instance=question)
        option_formset = OptionFormSet(request.POST)

        if question_form.is_valid() and option_formset.is_valid():
            question_form.save()

            for form in option_formset:
                if form.cleaned_data.get("DELETE"):
                    form.instance.delete()
                else:
                    opt = form.save(commit=False)
                    opt.question = question
                    opt.save()

            messages.success(request, "Question updated successfully!")
            return redirect("assessments:edit", pk=question.assessment.id)

        return render(request, self.template_name, {
            "question": question,
            "question_form": question_form,
            "option_formset": option_formset
        })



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
    


import openpyxl
from django.http import HttpResponse

class AssessmentSampleExcelView(LoginRequiredMixin, View):
    def get(self, request):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Assessment Template"

        ws.append(["Question", "Option A", "Option B", "Option C", "Option D", "Correct Option"])

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = 'attachment; filename="assessment_template.xlsx"'
        wb.save(response)
        return response


class AssessmentUploadExcelView(LoginRequiredMixin, TemplateView):
    template_name = "assessments/upload_excel.html"

    def post(self, request, *args, **kwargs):
        file = request.FILES.get("excel_file")
        title = request.POST.get("title")

        if not file:
            messages.error(request, "Please upload an Excel file.")
            return redirect("assessments:upload-excel")

        wb = openpyxl.load_workbook(file)
        sheet = wb.active

        rows = list(sheet.iter_rows(values_only=True))[1:]  # Skip header

        # Create assessment
        assessment = Assessment.objects.create(
            title=title,
            description=request.POST.get("description", ""),
            created_by=request.user,
            duration_minutes=request.POST.get("duration_minutes"),
            passing_score=request.POST.get("passing_score"),
        )

        # Loop rows → create questions and options
        for row in rows:
            if not row or not row[0]:
                continue

            q_text, optA, optB, optC, optD, correct = row

            q = AssessmentQuestion.objects.create(
                assessment=assessment,
                text=q_text
            )

            options = {
                "A": optA,
                "B": optB,
                "C": optC,
                "D": optD,
            }

            for key, text in options.items():
                if text:
                    AssessmentOption.objects.create(
                        question=q,
                        text=text,
                        is_correct=(correct == key)
                    )

        messages.success(request, "Assessment created successfully from Excel!")
        return redirect("assessments:list")
