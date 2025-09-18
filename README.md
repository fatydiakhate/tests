# Suite de Tests Fonctionnels - Audit Qualitatif BlogSphere

## 🚀 Stratégie de Test
- *Navigation* : Vérifier que les menus/liens redirigent vers les bonnes pages
- *Formulaires* : Vérifier les cas valides et invalides (login, register, création d'articles)
- *Données* : Vérifier que les données saisies sont bien enregistrées et affichées
- *Interface* : Vérifier la présence et le comportement des éléments critiques (boutons, champs, responsive)

## ⚙ Prérequis
- Python 3.10+
- Google Chrome + ChromeDriver
- Dépendances : pip install selenium
- L'application BlogSphere doit tourner en local : http://localhost:5173/

## 📁 Structure des Tests
/tests/
├── test_navigation.py      # Tests de navigation entre pages
├── test_formulaires.py     # Tests des formulaires (validation, soumission)
├── test_donnees.py         # Tests CRUD et persistance des données
├── test_interface.py       # Tests UX/UI et responsive design
└── test_complet_blogsphere.py  # Suite complète d'intégration

## ▶ Exécution
Depuis le dossier /tests :
bash
# Tests individuels
python test_navigation.py
python test_formulaires.py
python test_donnees.py
python test_interface.py


📸 Captures d'Écran Automatiques
Les tests génèrent automatiquement des captures d'écran lors :

. D'erreurs de test
. De problèmes de navigation
. D'échecs de formulaire
. De problèmes d'interface
Fichiers générés : screenshot_*.png, error_*.png, etc.

📊 Rapports de Test
Chaque script génère des rapports détaillés avec :
. Scores de performance
. Taux de réussite
. Recommandations d'amélioration

## **Pourquoi les captures d'écran apparaissent :**

Les captures d'écran sont créées automatiquement par vos scripts de test dans plusieurs situations :

### **1. Fonctions de capture intégrées :**
python
def take_screenshot(self, name):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{name}_{timestamp}.png"
    self.driver.save_screenshot(filename)

2. Déclencheurs automatiques :
. Erreurs de test : Quand une exception se produit
. Éléments non trouvés : Quand un sélecteur échoue
. Échecs de validation : Quand un formulaire ne se comporte pas comme attendu
. Problèmes de navigation : Quand une redirection échoue

3. But des captures :

. Débogage : Voir l'état de la page au moment de l'erreur
. Analyse post-test : Comprendre pourquoi un test a échoué
. Documentation : Preuves visuelles des problèmes détectés

4. Exemples de captures générées :

. error_register_form_20241203_143521.png
. navigation_error_20241203_143522.png
. interface_test_responsive_20241203_143523.png

Pour gérer les captures :
python# Désactiver les captures (dans setUp):
self.screenshot_enabled = False

# Ou créer un dossier dédié:
def take_screenshot(self, name):
    os.makedirs('screenshots', exist_ok=True)
    filename = f"screenshots/test_{name}_{timestamp}.png"
Les captures sont un outil de diagnostic précieux qui aide à identifier visuellement les problèmes dans votre application lors des tests automatisés.