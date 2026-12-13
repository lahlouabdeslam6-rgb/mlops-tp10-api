from django import forms


class TransactionForm(forms.Form):
    montant = forms.FloatField(label="Montant (MAD)", min_value=0, max_value=1_000_000)
    anciennete = forms.IntegerField(label="Ancienneté (mois)", min_value=0, max_value=600)
    freq_24h = forms.IntegerField(label="Opérations en 24 h", min_value=0, max_value=500)
    nuit = forms.TypedChoiceField(label="Créneau", choices=[(0, "Jour"), (1, "Nuit")], coerce=int)

    def clean_montant(self):
        amount = self.cleaned_data["montant"]
        if amount == 0:
            raise forms.ValidationError("Le montant doit être strictement positif.")
        return amount
