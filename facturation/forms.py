from django import forms

from .models import (
    Client,
    Produit,
    Facture,
    LigneFacture,
    Paiement
)


# ==========================
# FORMULAIRE CLIENT
# ==========================

class ClientForm(forms.ModelForm):

    class Meta:
        model = Client

        fields = [
            'nom',
            'email',
            'telephone'
        ]

        widgets = {
            'nom': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'email': forms.EmailInput(
                attrs={'class': 'form-control'}
            ),
            'telephone': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
        }


# ==========================
# FORMULAIRE PRODUIT
# ==========================

class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit

        fields = ['nom', 'prix', 'stock']

        widgets = {
            'nom': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'prix': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Entrez votre prix en FCFA',
                    'step': '0.01',
                    'min': '0'
                }
            ),

            'stock': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '0'
                }
            )
        }

# ==========================
# FORMULAIRE FACTURE
# ==========================

class FactureForm(forms.ModelForm):

    class Meta:
        model = Facture

        fields = [
            'client',
            'statut'
        ]

        widgets = {
            'client': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'statut': forms.Select(
                attrs={'class': 'form-select'}
            ),
        }


# ==========================
# FORMULAIRE LIGNE FACTURE
# ==========================

class LigneFactureForm(forms.ModelForm):

    class Meta:
        model = LigneFacture

        fields = [
            'facture',
            'produit',
            'quantite',
            'prix_unitaire'
        ]

        labels = {
            'prix_unitaire': 'Prix de vente (FCFA)'
        }

        widgets = {
            'facture': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'produit': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'quantite': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '1'
                }
            ),
            'prix_unitaire': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '0',
                    'step': '0.01'
                }
            ),
        }


# ==========================
# FORMULAIRE PAIEMENT
# ==========================

class PaiementForm(forms.ModelForm):

    class Meta:
        model = Paiement

        fields = [
            'facture',
            'montant',
            'mode_paiement'
        ]

        widgets = {
            'facture': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'montant': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '0',
                    'step': '0.01'
                }
            ),
            'mode_paiement': forms.Select(
                attrs={'class': 'form-select'}
            ),
        }