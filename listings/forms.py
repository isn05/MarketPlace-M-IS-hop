from django import forms
from .models import Listing, Comment, CATEGORIES


class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True

    def __init__(self, attrs=None):
        default_attrs = {'accept': 'image/*'}
        if attrs:
            default_attrs.update(attrs)
        super().__init__(attrs=default_attrs)
        self.attrs['multiple'] = True

    def value_from_datadict(self, data, files, name):
        return files.getlist(name)


class MultipleImageField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultipleFileInput(attrs={'class': 'form-control'}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        if not data:
            return []
        if isinstance(data, list):
            result = []
            for item in data:
                if item:
                    result.append(super().clean(item, initial))
            return result
        return [super().clean(data, initial)]


class ListingForm(forms.ModelForm):
    images = MultipleImageField(required=False, label='Photos')

    class Meta:
        model = Listing
        fields = ['title', 'description', 'price', 'category', 'city']
        labels = {
            'title': "Titre de l'annonce",
            'description': 'Description',
            'price': 'Prix (DH)',
            'category': 'Catégorie',
            'city': 'Ville',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != 'images':
                field.widget.attrs['class'] = 'form-control'


class SearchForm(forms.Form):
    q = forms.CharField(required=False, label='Rechercher', widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Titre, description...',
    }))
    category = forms.ChoiceField(
        choices=[('', 'Toutes catégories')] + list(CATEGORIES),
        required=False,
        label='Catégorie',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    city = forms.CharField(required=False, label='Ville', widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Ville...',
    }))
    price_min = forms.DecimalField(required=False, label='Prix min', widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': '0',
    }))
    price_max = forms.DecimalField(required=False, label='Prix max', widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': '9999',
    }))


class CommentForm(forms.ModelForm):
    class Meta:
        model   = Comment
        fields  = ['rating', 'content']
        labels  = {'rating': 'Note', 'content': ''}
        widgets = {
            # Le widget rating est rendu manuellement en HTML (étoiles CSS)
            # On cache le select natif — la valeur est injectée via JS
            'rating': forms.HiddenInput(),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Partagez votre avis sur cette annonce…',
            }),
        }
