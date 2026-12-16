from django.urls import path
from . import views

urlpatterns = [

    # ==========================
    # TABLEAU DE BORD
    # ==========================
    path(
        '',
        views.accueil,
        name='accueil'
    ),

    # ==========================
    # CLIENTS
    # ==========================
    path(
        'client/ajout/',
        views.ajouter_client,
        name='ajouter_client'
    ),

    path(
        'clients/',
        views.liste_clients,
        name='liste_clients'
    ),

    path(
        'client/modifier/<int:client_id>/',
        views.modifier_client,
        name='modifier_client'
    ),

    path(
        'client/supprimer/<int:client_id>/',
        views.supprimer_client,
        name='supprimer_client'
    ),

    # ==========================
    # PRODUITS
    # ==========================
    path(
        'produit/ajout/',
        views.ajouter_produit,
        name='ajouter_produit'
    ),

    path(
        'produits/',
        views.liste_produits,
        name='liste_produits'
    ),

    path(
        'produit/modifier/<int:produit_id>/',
        views.modifier_produit,
        name='modifier_produit'
    ),

    path(
        'produit/supprimer/<int:produit_id>/',
        views.supprimer_produit,
        name='supprimer_produit'
    ),

    # ==========================
    # FACTURES
    # ==========================
    path(
        'facture/ajouter/',
        views.ajouter_facture,
        name='ajouter_facture'
    ),

    path(
        'factures/',
        views.liste_factures,
        name='liste_factures'
    ),

    path(
        'facture/<int:facture_id>/',
        views.detail_facture,
        name='detail_facture'
    ),

    path(
        'facture/<int:facture_id>/pdf/',
        views.facture_pdf,
        name='facture_pdf'
    ),

    path(
        'facture/supprimer/<int:facture_id>/',
        views.supprimer_facture,
        name='supprimer_facture'
    ),

    # ==========================
    # LIGNES DE FACTURE
    # ==========================
    path(
        'ligne-facture/ajouter/',
        views.ajouter_ligne_facture,
        name='ajouter_ligne_facture'
    ),

    # ==========================
    # PAIEMENTS
    # ==========================
    path(
        'paiement/ajout/',
        views.ajouter_paiement,
        name='ajouter_paiement'
    ),

]