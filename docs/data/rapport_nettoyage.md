# Rapport de nettoyage NutriScope

- **Date** : 2026-12-08
- **Source** : Export Open Food Facts, périmètre France
- **Crédit** : Données issues d'[Open Food Facts](https://world.openfoodfacts.org) (ODbL pour la base, CC-BY-SA pour les images).

## 1. Volumétrie
 ### Avant nettoyage :  
 1258121
 ### Après nettoyage :  
 536646


## 2. Rapport de nettoyage
 ### Tableau des rapports :  
 | Règle | Lignes avant | Lignes après | Lignes touchées | Détail |
|---|---|---|---|---|
| typer_colonnes | 1258121 | 1258121 | 0 ||
| normalize_texts | 1258121 | 1258121 | 1231875 | noms_vides : 1 ; noms_majuscules : 15269 ; nutriscore_grade_unknown : 724324 ; environmental_score_grade_unknown : 765578 ; categories_tags_normalises : 677843 ; origins_tags_normalises : 372500 ; labels_tags_normalises : 670805 ; additives_tags_normalises : 336075 ; brands_tags_normalises : 690218 ; ingredients_tags_normalises : 336395 ; food_groups_tags_normalises : 1228825 ; marques_fusionnees : 88719 ;|
| Dédupliquer les codes | 1258121 | 1258093 | 28 | sans_code : 0 ; doublons_supprimes : 28 ;|
| normalize_units | 1258093 | 1258093 | 123694 | kcal_derivees : 357 ; kcal_recalculees : 112079 ; sel_derive : 0 ; sodium_derive : 0 ; sodium_recalcule : 11820 ;|
| limit_nutriments | 1258093 | 1258093 | 3415 | sugars_100g_negatifs : 0 ; sugars_100g_au_dessus : 39 ; carbohydrates_100g_negatifs : 0 ; carbohydrates_100g_au_dessus : 76 ; fat_100g_negatifs : 1 ; fat_100g_au_dessus : 38 ; saturated-fat_100g_negatifs : 1 ; saturated-fat_100g_au_dessus : 8 ; salt_100g_negatifs : 0 ; salt_100g_au_dessus : 42 ; proteins_100g_negatifs : 1 ; proteins_100g_au_dessus : 27 ; fiber_100g_negatifs : 18 ; fiber_100g_au_dessus : 17 ; sodium_100g_negatifs : 0 ; sodium_100g_au_dessus : 42 ; fruits-vegetables-legumes_100g_negatifs : 42 ; fruits-vegetables-legumes_100g_au_dessus : 2589 ; sucres : 391 ; satures : 216 ;|
| fix_energy | 1258093 | 1258093 | 5424 | nulles_recalculees : 376 ; nulles_invalidees_macros_aberrants : 0 ; >900_recalculees : 128 ; >900_invalidees : 74 ; incoherentes_recalculees : 4846 ;|
| traiter_categories_vides | 1258093 | 634321 | 697734 | categorie_vide : 623772 ; food_group_derive_de_vide : 697734 ; food_group_unknown_total : 697734 ; inclassables_supprimes : 623772 ;|
| strategie_manquants | 634321 | 536646 | 622170 | quantity → drop_column : 1 ; brands_tags → constant : 185139 ; labels_tags → constant : 306342 ; origins_tags → constant : 563322 ; ingredients_tags → constant : 339105 ; additives_tags → constant : 481705 ; energy-kcal_100g → flag : 118505 ; fat_100g → flag : 122088 ; saturated-fat_100g → flag : 123925 ; carbohydrates_100g → flag : 122256 ; sugars_100g → flag : 123352 ; fiber_100g → flag : 372817 ; proteins_100g → flag : 121525 ; salt_100g → flag : 139737 ; sodium_100g → flag : 139737 ; nova_group → mode : 340297 ; dropped_columns : ['quantity'] ; rows_dropped_no_nutrient : 97675 ;|



## 3. Anomalies métier
 ### Avant nettoyage :  
  Sucres > 100 g  : 39

 Matières grasses > 100 g  : 38

 Sel > 100 g  : 42

 Protéines > 100 g  : 27

 Énergie > 3 800 kJ  : 97

 Somme des macronutriments > 100 g  : 2672

 Valeurs négatives  : 

 | energy_100g | sugars_100g | carbohydrates_100g | fat_100g | saturated-fat_100g | salt_100g | proteins_100g | fiber_100g | sodium_100g | fruits-vegetables-legumes_100g |
|---|---|---|---|---|---|---|---|---|---|
| 7 | 0 | 0 | 1 | 1 | 0 | 1 | 18 | 0 | 42 |



 ### Après nettoyage :  
  Sucres > 100 g  : 0

 Matières grasses > 100 g  : 0

 Sel > 100 g  : 0

 Protéines > 100 g  : 0

 Énergie > 3 800 kJ  : 0

 Somme des macronutriments > 100 g  : 1299

 Valeurs négatives  : 

 | energy_100g | sugars_100g | carbohydrates_100g | fat_100g | saturated-fat_100g | salt_100g | proteins_100g | fiber_100g | sodium_100g | fruits-vegetables-legumes_100g |
|---|---|---|---|---|---|---|---|---|---|
| 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |





## 4. Manquants
 ### Avant nettoyage :  
  energy-kcal_100g : 376507

 sugars_100g : 383545

 carbohydrates_100g : 383131

 fat_100g : 383338

 saturated-fat_100g : 384538

 salt_100g : 440753

 proteins_100g : 381685

 fiber_100g : 887103

 sodium_100g : 440753

 fruits-vegetables-legumes_100g : 932833


 ### Après nettoyage :  
  energy-kcal_100g : 20830

 sugars_100g : 25677

 carbohydrates_100g : 24581

 fat_100g : 24413

 saturated-fat_100g : 26250

 salt_100g : 42062

 proteins_100g : 23850

 fiber_100g : 275142

 sodium_100g : 42062

 fruits-vegetables-legumes_100g : 251115




## 5. Produits par rayon après nettoyage
 ### Produits par rayon :  
  alcoholic-beverages : 8505

 baby-foods-and-milks : 2403

 beverages : 41654

 cereals-and-potatoes : 49962

 composite-foods : 36132

 fats-and-sauces : 35359

 fish-meat-eggs : 86554

 fruits-and-vegetables : 34801

 milk-and-dairy-products : 56639

 salty-snacks : 27467

 sugary-snacks : 103148

 unknown : 54022




## 6. Colonnes ajoutées et retirées
 ### Colonnes ajoutées :  
 `carbohydrates_100g_empty`, `category_empty`, `energy-kcal_100g_empty`, `fat_100g_empty`, `fiber_100g_empty`, `food_group`, `main_category`, `proteins_100g_empty`, `salt_100g_empty`, `saturated-fat_100g_empty`, `sodium_100g_empty`, `sugars_100g_empty`
 ### Colonnes supprimées :  
 `quantity`

