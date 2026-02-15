# StockDesk | Gestion de Stock — تدبير المخزون

StockDesk est une application simple pour gérer un stock (produits, entrées/sorties, historique, rapports PDF/Excel).
StockDesk هو برنامج بسيط لتدبير المخزون (المنتجات، الدخول/الخروج، السجل، تقارير PDF/Excel).

## Fonctionnalités | المميزات
- Connexion (Utilisateur / Code) + Admin (première fois)
- Produits: Ajouter / Modifier / Supprimer (soft delete)
- Recherche + Filtre par Magasin (1/2)
- Historique: Entrées / Sorties + Vider l'historique (tout ou mois)
- Rapports PDF / Excel (enregistrés sur le Bureau: `rapport_genere`)

## Installation | التثبيت
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt