from django import forms
from django.contrib.auth.models import User
from .models import Ocorrencia, PerfilUsuario


class UsuarioUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username']
        labels = {
            'first_name': 'Nome',
            'last_name': 'Sobrenome',
            'username': 'Nome de usuário (@)',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Seu nome'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Seu sobrenome'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ex: biancamuniz'}),
        }


class PerfilForm(forms.ModelForm):
    class Meta:
        model = PerfilUsuario
        fields = ['foto_perfil', 'bio']
        widgets = {
            'foto_perfil': forms.FileInput(attrs={'class': 'form-control'}),
            'bio': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Voluntário de resgate animal em Viçosa...'}),
        }


class OcorrenciaForm(forms.ModelForm):
    class Meta:
        model = Ocorrencia
        fields = [
            'titulo', 'categoria', 'urgencia', 'foto', 'foto2', 'foto3',
            'endereco_referencia', 'latitude', 'longitude', 'descricao'
        ]
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Cachorro ferido próximo à praça / Entulho na estrada'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'urgencia': forms.Select(attrs={'class': 'form-select'}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
            'foto2': forms.FileInput(attrs={'class': 'form-control'}),
            'foto3': forms.FileInput(attrs={'class': 'form-control'}),
            'endereco_referencia': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rua, bairro, estrada ou ponto de referência'}),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descreva os detalhes da situação...'}),
        }


class OcorrenciaEditForm(forms.ModelForm):
    class Meta:
        model = Ocorrencia
        fields = [
            'titulo', 'categoria', 'urgencia', 'status', 'foto', 'foto2', 'foto3',
            'endereco_referencia', 'latitude', 'longitude', 'descricao'
        ]
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'urgencia': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select fw-bold'}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
            'foto2': forms.FileInput(attrs={'class': 'form-control'}),
            'foto3': forms.FileInput(attrs={'class': 'form-control'}),
            'endereco_referencia': forms.TextInput(attrs={'class': 'form-control'}),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }