from django.forms import ModelForm
from django import forms # to custumize
from .models import Project, Review

class ProjectForm(ModelForm):
    class Meta:
        model = Project
        # fields = '__all__'
        fields = ['title','featured_image','description','demo_link','source_link','tags']
        # custumize form inide the calss beacuse we cant add styles to the auto generated form input {{form}}:
        widgets={
            'tags':forms.CheckboxSelectMultiple(),
        }
        # to add some clases 

    def __init__(self, *args, **kwargs):
        super(ProjectForm, self).__init__( *args, **kwargs) # inheriting form project form , telling it witch class we will be modifing

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})
        # self.fields['title'].widget.attrs.update({'class':'input','placeholder':'Add title'})
        # # So we went into this field right here title. We use the init method here and we're just going to override it. We select that, we go into the widgets attributes and we want to update a specific attribute and we told it to update the class and go ahead and make that an input field or add this class to it.
        # self.fields['description'].widget.attrs.update({'class':'input'})


class ReviewForm(ModelForm):
    class Meta:
        model = Review
        fields = ['value','body']

        labels = { # remplaces values in the placeholders
            'value':'place your vote',
            'body':'add a comment with your vote'
        }

    def __init__(self, *args, **kwargs):
        super(ReviewForm, self).__init__( *args, **kwargs) 

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})