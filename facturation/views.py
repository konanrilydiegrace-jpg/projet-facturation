from io import BytesIO
from pathlib import Path
import re
from urllib.parse import quote

from django.contrib.auth.decorators import login_required
from django.contrib.staticfiles import finders
from django.db import transaction
from django.db.models import F
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from xhtml2pdf import pisa

from .models import (
    Client,
    Produit,
    Facture,
    LigneFacture,
    Paiement
)

from .forms import (
    ClientForm,
    ProduitForm,
    FactureForm,
    LigneFactureForm,
    PaiementForm
)


def formater_telephone_whatsapp(telephone, indicatif_defaut="228"):
    if not telephone:
        return ""
    chiffres = re.sub(r"\D", "", str(telephone))
    if not chiffres:
        return ""
    if len(chiffres) == 8 and indicatif_defaut:
        return f"{indicatif_defaut}{chiffres}"
    return chiffres


# ===================================
# TABLEAU DE BORD
# ===================================

@login_required
def accueil(request):
    user = request.user
    factures_user = Facture.objects.filter(utilisateur=user)
    paiements_user = Paiement.objects.filter(facture__utilisateur=user)

    nb_clients = Client.objects.filter(utilisateur=user).count()
    nb_produits = Produit.objects.filter(utilisateur=user).count()
    nb_factures = factures_user.count()
    nb_paiements = paiements_user.count()

    chiffre_affaires = sum(
        paiement.montant
        for paiement in paiements_user
    )

    contexte = {
        'nb_clients': nb_clients,
        'nb_produits': nb_produits,
        'nb_factures': nb_factures,
        'nb_paiements': nb_paiements,
        'chiffre_affaires': chiffre_affaires,
    }

    return render(
        request,
        'accueil.html',
        contexte
    )


# ===================================
# CLIENTS
# ===================================

@login_required
def ajouter_client(request):
    form = ClientForm(request.POST or None)

    if form.is_valid():
        client = form.save(commit=False)
        client.utilisateur = request.user
        client.save()
        return redirect('liste_clients')

    return render(
        request,
        'clients/ajouter.html',
        {'form': form}
    )


@login_required
def liste_clients(request):
    recherche = request.GET.get('q')

    clients = Client.objects.filter(utilisateur=request.user)

    if recherche:
        clients = clients.filter(
            nom__icontains=recherche
        )

    return render(
        request,
        'clients/liste.html',
        {'clients': clients}
    )


@login_required
def modifier_client(request, client_id):
    client = get_object_or_404(
        Client,
        id=client_id,
        utilisateur=request.user
    )

    form = ClientForm(
        request.POST or None,
        instance=client
    )

    if form.is_valid():
        form.save()
        return redirect('liste_clients')

    return render(
        request,
        'clients/modifier.html',
        {'form': form}
    )


@login_required
def supprimer_client(request, client_id):
    client = get_object_or_404(
        Client,
        id=client_id,
        utilisateur=request.user
    )

    if request.method == "POST":
        client.delete()
        return redirect('liste_clients')

    return render(
        request,
        'clients/supprimer.html',
        {'client': client}
    )


# ===================================
# PRODUITS
# ===================================

@login_required
def ajouter_produit(request):
    if request.method == "POST":
        form = ProduitForm(request.POST)

        if form.is_valid():
            produit = form.save(commit=False)
            produit.utilisateur = request.user
            produit.save()
            return redirect('liste_produits')

    else:
        form = ProduitForm()

    return render(
        request,
        'produits/ajouter.html',
        {'form': form}
    )


@login_required
def liste_produits(request):
    recherche = request.GET.get('q')

    produits = Produit.objects.filter(utilisateur=request.user)

    if recherche:
        produits = produits.filter(
            nom__icontains=recherche
        )

    return render(
        request,
        'produits/liste.html',
        {'produits': produits}
    )


@login_required
def modifier_produit(request, produit_id):
    produit = get_object_or_404(
        Produit,
        id=produit_id,
        utilisateur=request.user
    )

    form = ProduitForm(
        request.POST or None,
        instance=produit
    )

    if form.is_valid():
        form.save()
        return redirect('liste_produits')

    return render(
        request,
        'produits/modifier.html',
        {'form': form}
    )


@login_required
def supprimer_produit(request, produit_id):
    produit = get_object_or_404(
        Produit,
        id=produit_id,
        utilisateur=request.user
    )

    if request.method == "POST":
        produit.delete()
        return redirect('liste_produits')

    return render(
        request,
        'produits/supprimer.html',
        {'produit': produit}
    )


# ===================================
# FACTURES
# ===================================

@login_required
def ajouter_facture(request):
    user = request.user
    clients = Client.objects.filter(utilisateur=user)
    produits = Produit.objects.filter(utilisateur=user, stock__gt=0)

    if request.method == "POST":
        client_id = request.POST.get("client")
        produits_ids = request.POST.getlist("produits")

        erreur = None
        articles = []

        if not client_id or not produits_ids:
            erreur = "Sélectionnez un client et au moins un article."

        else:
            client = get_object_or_404(
                Client,
                id=client_id,
                utilisateur=user
            )

            produits_selectionnes = Produit.objects.filter(
                id__in=produits_ids,
                utilisateur=user
            )

            if produits_selectionnes.count() != len(set(produits_ids)):
                erreur = "Un article sélectionné est introuvable."

            if not erreur:
                for produit in produits_selectionnes:
                    try:
                        quantite = int(
                            request.POST.get(
                                f"quantite_{produit.id}", "0"
                            )
                        )
                    except (ValueError, TypeError):
                        quantite = 0

                    if quantite <= 0:
                        erreur = "La quantité doit être supérieure à zéro."
                        break

                    if quantite > produit.stock:
                        erreur = (
                            f"Stock insuffisant pour {produit.nom}."
                        )
                        break

                    articles.append((produit, quantite))

        if not erreur:
            try:
                with transaction.atomic():
                    facture = Facture.objects.create(
                        utilisateur=user,
                        client=client,
                        statut="EN_ATTENTE"
                    )

                    for produit, quantite in articles:
                        stock_modifie = Produit.objects.filter(
                            id=produit.id,
                            utilisateur=user,
                            stock__gte=quantite
                        ).update(
                            stock=F("stock") - quantite
                        )

                        if stock_modifie == 0:
                            raise ValueError(
                                f"Stock insuffisant pour {produit.nom}."
                            )

                        LigneFacture.objects.create(
                            facture=facture,
                            produit=produit,
                            quantite=quantite,
                            prix_unitaire=produit.prix
                        )

                return redirect(
                    'detail_facture',
                    facture_id=facture.id
                )

            except ValueError as e:
                erreur = str(e)

        return render(
            request,
            'factures/ajouter.html',
            {
                'clients': clients,
                'produits': Produit.objects.filter(utilisateur=user, stock__gt=0),
                'erreur': erreur
            }
        )

    return render(
        request,
        'factures/ajouter.html',
        {
            'clients': clients,
            'produits': produits
        }
    )


@login_required
def liste_factures(request):
    factures = Facture.objects.filter(utilisateur=request.user)

    return render(
        request,
        'factures/liste.html',
        {'factures': factures}
    )


@login_required
def detail_facture(request, facture_id):
    facture = get_object_or_404(
        Facture,
        id=facture_id,
        utilisateur=request.user
    )

    lignes = LigneFacture.objects.filter(
        facture=facture
    )

    paiements = Paiement.objects.filter(
        facture=facture
    )

    lignes_texte = []
    for ligne in lignes:
        lignes_texte.append(
            f"- {ligne.produit.nom} | Qté : {ligne.quantite} | "
            f"PU : {ligne.prix_unitaire} FCFA | Montant : {ligne.montant} FCFA"
        )

    if not lignes_texte:
        lignes_texte.append("- Aucun article enregistré.")

    paiements_texte = []
    for paiement in paiements:
        paiements_texte.append(
            f"- {paiement.date_paiement} | {paiement.montant} FCFA | "
            f"{paiement.get_mode_paiement_display()}"
        )

    if not paiements_texte:
        paiements_texte.append("- Aucun paiement enregistré.")

    client_email = facture.client.email if facture.client.email else "Non renseigné"
    client_tel = (
        getattr(facture.client, "telephone", "")
        or getattr(facture.client, "tel", "")
        or "Non renseigné"
    )

    message = (
        f"============================\n"
        f"FACTURE N° {facture.id}\n"
        f"============================\n"
        f"Date : {facture.date_facture}\n"
        f"Statut : {facture.get_statut_display()}\n\n"
        f"--- CLIENT ---\n"
        f"Nom : {facture.client.nom}\n"
        f"Téléphone : {client_tel}\n"
        f"Email : {client_email}\n\n"
        f"--- ARTICLES ---\n"
        + "\n".join(lignes_texte)
        + f"\n\n--- RÉSUMÉ ---\n"
        f"Total : {facture.montant_total} FCFA\n"
        f"Total payé : {facture.total_paye} FCFA\n"
        f"Reste à payer : {facture.reste_a_payer} FCFA\n\n"
        f"--- PAIEMENTS ---\n"
        + "\n".join(paiements_texte)
    )

    telephone_wa = formater_telephone_whatsapp(
        getattr(facture.client, "telephone", "")
        or getattr(facture.client, "tel", "")
    )

    if telephone_wa:
        whatsapp_url = f"https://wa.me/{telephone_wa}?text={quote(message)}"
    else:
        whatsapp_url = f"https://wa.me/?text={quote(message)}"

    return render(
        request,
        'factures/detail.html',
        {
            'facture': facture,
            'lignes': lignes,
            'paiements': paiements,
            'whatsapp_url': whatsapp_url,
        }
    )


@login_required
def facture_pdf(request, facture_id):
    facture = get_object_or_404(
        Facture,
        id=facture_id,
        utilisateur=request.user
    )

    lignes = LigneFacture.objects.filter(
        facture=facture
    )

    paiements = Paiement.objects.filter(
        facture=facture
    )

    logo_path = finders.find('img/logo_entreprise.png')
    logo_url = Path(logo_path).as_uri() if logo_path else ''

    html_string = render_to_string(
        'factures/pdf.html',
        {
            'facture': facture,
            'lignes': lignes,
            'paiements': paiements,
            'logo_url': logo_url,
        }
    )

    result = BytesIO()
    pdf = pisa.CreatePDF(
        BytesIO(html_string.encode("UTF-8")),
        dest=result
    )

    if pdf.err:
        return HttpResponse(
            "Erreur lors de la génération du PDF",
            status=500
        )

    response = HttpResponse(
        result.getvalue(),
        content_type="application/pdf"
    )
    response["Content-Disposition"] = (
        f'inline; filename="facture_{facture.id}.pdf"'
    )
    return response


@login_required
def supprimer_facture(request, facture_id):
    facture = get_object_or_404(
        Facture,
        id=facture_id,
        utilisateur=request.user
    )

    if request.method == "POST":
        facture.delete()
        return redirect('liste_factures')

    return render(
        request,
        'factures/supprimer.html',
        {'facture': facture}
    )


# ===================================
# LIGNES DE FACTURE
# ===================================

@login_required
def ajouter_ligne_facture(request):
    user = request.user
    form = LigneFactureForm(request.POST or None)
    form.fields['facture'].queryset = Facture.objects.filter(utilisateur=user)
    form.fields['produit'].queryset = Produit.objects.filter(utilisateur=user)

    if form.is_valid():
        ligne = form.save(commit=False)

        with transaction.atomic():
            stock_modifie = Produit.objects.filter(
                id=ligne.produit.id,
                utilisateur=user,
                stock__gte=ligne.quantite
            ).update(
                stock=F("stock") - ligne.quantite
            )

            if stock_modifie == 0:
                form.add_error('quantite', "Stock insuffisant pour ce produit.")
            else:
                ligne.save()
                return redirect('liste_factures')

    return render(
        request,
        'factures/ligne_ajouter.html',
        {'form': form}
    )


# ===================================
# PAIEMENTS
# ===================================

@login_required
def ajouter_paiement(request):
    form = PaiementForm(request.POST or None)
    form.fields['facture'].queryset = Facture.objects.filter(utilisateur=request.user)

    if form.is_valid():
        form.save()
        return redirect('accueil')

    return render(
        request,
        'paiements/ajouter.html',
        {'form': form}
    )