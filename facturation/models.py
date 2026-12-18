from django.conf import settings
from django.db import models


class Client(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='clients',
    )
    nom = models.CharField(max_length=100)
    email = models.EmailField()
    telephone = models.CharField(max_length=20)

    def __str__(self):
        return self.nom


class Produit(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='produits',
    )
    nom = models.CharField(max_length=100)
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)

    def __str__(self):
        return self.nom


class Facture(models.Model):
    STATUTS = [
        ('EN_ATTENTE', 'En attente'),
        ('PAYEE', 'Payée'),
        ('PARTIELLE', 'Partiellement payée'),
    ]

    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='factures',
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
    )
    date_facture = models.DateField(
        auto_now_add=True,
    )
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='EN_ATTENTE',
    )

    def montant_total(self):
        total = 0
        for ligne in self.lignefacture_set.all():
            total += ligne.quantite * ligne.prix_unitaire
        return total

    def total_paye(self):
        total = 0
        for paiement in self.paiement_set.all():
            total += paiement.montant
        return total

    def reste_a_payer(self):
        return self.montant_total() - self.total_paye()

    def __str__(self):
        return f"Facture {self.id}"


class LigneFacture(models.Model):
    facture = models.ForeignKey(
        Facture,
        on_delete=models.CASCADE,
    )
    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
    )
    quantite = models.PositiveIntegerField()
    prix_unitaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    def montant(self):
        return self.quantite * self.prix_unitaire

    def __str__(self):
        return f"{self.produit.nom} x {self.quantite}"


class Paiement(models.Model):
    MODES_PAIEMENT = [
        ('ESPECES', 'Espèces'),
        ('CARTE', 'Carte bancaire'),
        ('VIREMENT', 'Virement'),
        ('MOBILE', 'Mobile Money'),
    ]

    facture = models.ForeignKey(
        Facture,
        on_delete=models.CASCADE,
    )
    montant = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )
    date_paiement = models.DateField(
        auto_now_add=True,
    )
    mode_paiement = models.CharField(
        max_length=20,
        choices=MODES_PAIEMENT,
    )

    def __str__(self):
        return f"Paiement {self.id}"