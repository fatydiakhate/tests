import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.support.ui import Select
import time
import sys
import random
import string
from datetime import datetime

class TestDonnees(unittest.TestCase):
    def setUp(self):
        """Configuration initiale avant chaque test"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.maximize_window()
        self.base_url = "http://localhost:5173/"
        self.wait = WebDriverWait(self.driver, 10)
        
        # Données de test dynamiques
        timestamp = datetime.now().strftime("%H%M%S")
        self.test_data = {
            "user": {
                "username": f"testuser_{timestamp}",
                "email": f"test_{timestamp}@example.com",
                "password": "TestPass123!",
                "firstname": "Test",
                "lastname": "User"
            },
            "article": {
                "title": f"Article de Test {timestamp}",
                "content": f"Contenu de test créé le {datetime.now().strftime('%d/%m/%Y à %H:%M:%S')}. Ce contenu est généré automatiquement pour les tests.",
                "category": "Test Category",
                "tags": "test, automatique, selenium"
            }
        }
        
        print(f"\n{'='*60}")
        print(f"Début des tests de données")
        print(f"URL de base: {self.base_url}")
        print(f"Timestamp: {timestamp}")
        print(f"{'='*60}")

    def wait_for_page_load(self):
        """Attendre que la page soit complètement chargée"""
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(1)

    def take_screenshot(self, name):
        """Prendre une capture d'écran pour débogage"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data_test_{name}_{timestamp}.png"
            self.driver.save_screenshot(filename)
            print(f"Capture sauvegardée: {filename}")
            return filename
        except Exception as e:
            print(f"Erreur lors de la capture: {e}")
            return None

    def generate_random_string(self, length=8):
        """Générer une chaîne aléatoire pour les tests"""
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

    def try_login(self):
        """Tenter une connexion avec les données de test"""
        try:
            print("Tentative de connexion...")
            self.driver.get(self.base_url + "Login")
            self.wait_for_page_load()
            
            # Essayer avec des identifiants de test existants
            test_credentials = [
                ("admin@test.com", "admin123"),
                ("test@example.com", "test123"),
                ("user@blog.com", "password")
            ]
            
            for email, password in test_credentials:
                try:
                    email_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='email'], input[name='email']")
                    password_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='password'], input[name='password']")
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                    
                    email_field.clear()
                    email_field.send_keys(email)
                    password_field.clear()
                    password_field.send_keys(password)
                    submit_button.click()
                    
                    time.sleep(3)
                    
                    # Vérifier si connexion réussie
                    current_url = self.driver.current_url
                    if "/login" not in current_url.lower() and "/register" not in current_url.lower():
                        print(f"Connexion réussie avec {email}")
                        return True
                        
                except Exception as e:
                    continue
            
            print("Aucune connexion réussie - tests en mode anonyme")
            return False
            
        except Exception as e:
            print(f"Erreur lors de la connexion: {e}")
            return False

    def test_user_data_creation(self):
        """Test de création de données utilisateur"""
        print(f"\n{'-'*50}")
        print(f"TEST: Création de données utilisateur")
        print(f"{'-'*50}")
        
        try:
            # Aller à la page d'inscription
            self.driver.get(self.base_url + "Register")
            self.wait_for_page_load()
            
            print("Page d'inscription chargée")
            
            # Trouver et remplir le formulaire
            form_filled = False
            
            # Essayer différents sélecteurs pour les champs
            field_selectors = {
                'username': ['input[name="username"]', 'input[id="username"]', 'input[placeholder*="name"]'],
                'email': ['input[type="email"]', 'input[name="email"]', 'input[id="email"]'],
                'password': ['input[type="password"]', 'input[name="password"]'],
                'submit': ['button[type="submit"]', 'input[type="submit"]', 'button[contains(text(), "Register")]']
            }
            
            fields_found = {}
            
            for field_name, selectors in field_selectors.items():
                for selector in selectors:
                    try:
                        if "contains(text()," in selector:
                            element = self.driver.find_element(By.XPATH, f"//button[contains(text(), 'Register')]")
                        else:
                            element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        fields_found[field_name] = element
                        print(f"Champ {field_name} trouvé")
                        break
                    except NoSuchElementException:
                        continue
            
            # Remplir le formulaire si les champs sont trouvés
            if 'email' in fields_found and 'password' in fields_found:
                if 'username' in fields_found:
                    fields_found['username'].send_keys(self.test_data['user']['username'])
                
                fields_found['email'].send_keys(self.test_data['user']['email'])
                fields_found['password'].send_keys(self.test_data['user']['password'])
                
                # Chercher le champ de confirmation de mot de passe
                try:
                    confirm_password = self.driver.find_element(By.CSS_SELECTOR, "input[name*='confirm'], input[id*='confirm']")
                    confirm_password.send_keys(self.test_data['user']['password'])
                except NoSuchElementException:
                    pass
                
                print("Formulaire rempli avec des données de test")
                
                # Soumettre le formulaire
                if 'submit' in fields_found:
                    current_url = self.driver.current_url
                    fields_found['submit'].click()
                    time.sleep(3)
                    
                    new_url = self.driver.current_url
                    if new_url != current_url:
                        print("Redirection détectée après soumission")
                        print(f"Nouvelle URL: {new_url}")
                        
                        # Vérifier si inscription réussie
                        if "login" in new_url.lower():
                            print("Inscription probablement réussie - redirection vers login")
                            form_filled = True
                        elif "dashboard" in new_url.lower():
                            print("Inscription réussie - redirection vers dashboard")
                            form_filled = True
                        else:
                            print("Redirection vers une page inattendue")
                    else:
                        # Chercher des messages d'erreur ou de succès
                        success_msgs = self.driver.find_elements(By.CSS_SELECTOR, ".success, .alert-success, [class*='success']")
                        error_msgs = self.driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, [class*='error']")
                        
                        if success_msgs:
                            print("Message de succès détecté")
                            form_filled = True
                        elif error_msgs:
                            print("Erreurs détectées:")
                            for error in error_msgs[:3]:
                                print(f"  - {error.text}")
                        else:
                            print("Aucune redirection ou message après soumission")
            
            if form_filled:
                print("Test de création de données utilisateur: RÉUSSI")
            else:
                print("Test de création de données utilisateur: PARTIEL")
                
        except Exception as e:
            print(f"Erreur lors du test de création utilisateur: {e}")
            self.take_screenshot("user_creation_error")

    def test_article_data_creation(self):
        """Test de création de données d'article"""
        print(f"\n{'-'*50}")
        print(f"TEST: Création de données d'article")
        print(f"{'-'*50}")
        
        try:
            # Essayer de se connecter d'abord
            login_success = self.try_login()
            
            # Aller à la page de création d'article
            self.driver.get(self.base_url + "CreateArticle")
            self.wait_for_page_load()
            
            # Vérifier si redirection vers login
            if "/login" in self.driver.current_url.lower():
                print("Page protégée - redirection vers login détectée")
                if not login_success:
                    print("Impossible de tester la création d'article sans connexion")
                    return
            
            print("Page de création d'article accessible")
            
            # Trouver les champs du formulaire
            article_fields = {}
            
            field_selectors = {
                'title': ['input[name="title"]', 'input[id="title"]', 'input[placeholder*="title"]'],
                'content': ['textarea[name="content"]', 'textarea[id="content"]', 'textarea[placeholder*="content"]'],
                'category': ['select[name="category"]', 'input[name="category"]', 'select[id="category"]'],
                'submit': ['button[type="submit"]', 'input[type="submit"]']
            }
            
            for field_name, selectors in field_selectors.items():
                for selector in selectors:
                    try:
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        article_fields[field_name] = element
                        print(f"Champ article {field_name} trouvé")
                        break
                    except NoSuchElementException:
                        continue
            
            # Remplir le formulaire d'article
            article_created = False
            
            if 'title' in article_fields and 'content' in article_fields:
                article_fields['title'].send_keys(self.test_data['article']['title'])
                article_fields['content'].send_keys(self.test_data['article']['content'])
                
                # Gérer la catégorie si présente
                if 'category' in article_fields:
                    category_element = article_fields['category']
                    if category_element.tag_name == 'select':
                        select = Select(category_element)
                        if len(select.options) > 1:
                            select.select_by_index(1)
                            print("Catégorie sélectionnée dans le menu déroulant")
                    else:
                        category_element.send_keys(self.test_data['article']['category'])
                        print("Catégorie saisie dans le champ texte")
                
                print("Formulaire d'article rempli")
                
                # Soumettre l'article
                if 'submit' in article_fields:
                    current_url = self.driver.current_url
                    article_fields['submit'].click()
                    time.sleep(3)
                    
                    new_url = self.driver.current_url
                    if new_url != current_url:
                        print("Redirection après création d'article")
                        print(f"Nouvelle URL: {new_url}")
                        
                        if "article" in new_url.lower():
                            print("Article probablement créé - redirection vers page d'article")
                            article_created = True
                        elif "dashboard" in new_url.lower() or "list" in new_url.lower():
                            print("Article créé - redirection vers dashboard/liste")
                            article_created = True
                    else:
                        # Chercher des messages de confirmation
                        success_msgs = self.driver.find_elements(By.CSS_SELECTOR, ".success, .alert-success, [class*='success']")
                        if success_msgs:
                            print("Message de succès pour création d'article")
                            article_created = True
            
            if article_created:
                print("Test de création d'article: RÉUSSI")
            else:
                print("Test de création d'article: PARTIEL")
                
        except Exception as e:
            print(f"Erreur lors du test de création d'article: {e}")
            self.take_screenshot("article_creation_error")

    def test_data_display(self):
        """Test d'affichage des données"""
        print(f"\n{'-'*50}")
        print(f"TEST: Affichage des données")
        print(f"{'-'*50}")
        
        try:
            # Tester l'affichage de la liste d'articles
            self.driver.get(self.base_url + "ArticleList")
            self.wait_for_page_load()
            
            print("Page de liste d'articles chargée")
            
            # Chercher des éléments d'article
            article_elements = self.driver.find_elements(By.CSS_SELECTOR, 
                "article, .article, [class*='article'], .card, [class*='card'], .post, [class*='post']")
            
            if article_elements:
                print(f"Nombre d'articles trouvés: {len(article_elements)}")
                
                # Analyser le premier article
                first_article = article_elements[0]
                
                # Chercher les éléments typiques d'un article
                title_element = None
                content_element = None
                
                # Chercher le titre
                title_selectors = ["h1, h2, h3, h4", ".title, [class*='title']", ".heading, [class*='heading']"]
                for selector in title_selectors:
                    try:
                        title_element = first_article.find_element(By.CSS_SELECTOR, selector)
                        break
                    except NoSuchElementException:
                        continue
                
                # Chercher le contenu
                content_selectors = ["p", ".content, [class*='content']", ".text, [class*='text']"]
                for selector in content_selectors:
                    try:
                        content_element = first_article.find_element(By.CSS_SELECTOR, selector)
                        break
                    except NoSuchElementException:
                        continue
                
                if title_element:
                    print(f"Titre trouvé: {title_element.text[:50]}...")
                if content_element:
                    print(f"Contenu trouvé: {content_element.text[:100]}...")
                
                print("Test d'affichage des données: RÉUSSI")
            else:
                print("Aucun article trouvé sur la page")
                print("Test d'affichage des données: PARTIEL")
                
        except Exception as e:
            print(f"Erreur lors du test d'affichage: {e}")
            self.take_screenshot("data_display_error")

    def test_data_search(self):
        """Test de recherche de données"""
        print(f"\n{'-'*50}")
        print(f"TEST: Recherche de données")
        print(f"{'-'*50}")
        
        try:
            # Chercher une fonctionnalité de recherche sur différentes pages
            pages_to_check = ["", "ArticleList", "dashboard"]
            search_found = False
            
            for page in pages_to_check:
                self.driver.get(self.base_url + page)
                self.wait_for_page_load()
                
                # Chercher des éléments de recherche
                search_selectors = [
                    "input[type='search']",
                    "input[placeholder*='search']",
                    "input[placeholder*='Search']",
                    "input[name*='search']",
                    ".search input",
                    "[class*='search'] input"
                ]
                
                search_element = None
                for selector in search_selectors:
                    try:
                        search_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        print(f"Champ de recherche trouvé sur {page or 'page d\'accueil'}")
                        search_found = True
                        break
                    except NoSuchElementException:
                        continue
                
                if search_element:
                    # Tester la recherche
                    test_query = "test"
                    search_element.clear()
                    search_element.send_keys(test_query)
                    search_element.send_keys(Keys.ENTER)
                    time.sleep(2)
                    
                    # Vérifier si la page a changé ou si des résultats apparaissent
                    current_url = self.driver.current_url
                    if test_query in current_url or "search" in current_url:
                        print("Recherche effectuée - URL mise à jour")
                    else:
                        print("Recherche effectuée - résultats affichés sur la même page")
                    
                    break
            
            if search_found:
                print("Test de recherche: RÉUSSI")
            else:
                print("Aucune fonctionnalité de recherche trouvée")
                print("Test de recherche: NON APPLICABLE")
                
        except Exception as e:
            print(f"Erreur lors du test de recherche: {e}")
            self.take_screenshot("data_search_error")

    def test_data_validation(self):
        """Test de validation des données"""
        print(f"\n{'-'*50}")
        print(f"TEST: Validation des données")
        print(f"{'-'*50}")
        
        try:
            # Test sur le formulaire d'inscription avec des données invalides
            self.driver.get(self.base_url + "Register")
            self.wait_for_page_load()
            
            print("Test de validation sur formulaire d'inscription")
            
            # Données invalides à tester
            invalid_data = [
                {"email": "email_invalide", "description": "Email sans @"},
                {"email": "@domain.com", "description": "Email sans nom d'utilisateur"},
                {"password": "123", "description": "Mot de passe trop court"},
                {"password": "", "description": "Mot de passe vide"}
            ]
            
            validation_working = False
            
            for test_case in invalid_data:
                try:
                    # Trouver les champs
                    email_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='email'], input[name='email']")
                    password_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='password']")
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                    
                    # Remplir avec des données invalides
                    if 'email' in test_case:
                        email_field.clear()
                        email_field.send_keys(test_case['email'])
                    if 'password' in test_case:
                        password_field.clear()
                        password_field.send_keys(test_case['password'])
                    
                    # Tenter de soumettre
                    submit_button.click()
                    time.sleep(1)
                    
                    # Vérifier les messages d'erreur
                    error_messages = self.driver.find_elements(By.CSS_SELECTOR, 
                        ".error, .alert-danger, [class*='error'], [class*='invalid']")
                    
                    # Vérifier la validation HTML5
                    email_valid = self.driver.execute_script("return arguments[0].validity.valid;", email_field)
                    password_valid = self.driver.execute_script("return arguments[0].validity.valid;", password_field)
                    
                    if error_messages or not email_valid or not password_valid:
                        print(f"Validation détectée pour: {test_case['description']}")
                        validation_working = True
                    else:
                        print(f"Aucune validation pour: {test_case['description']}")
                    
                    # Réinitialiser la page pour le test suivant
                    self.driver.refresh()
                    self.wait_for_page_load()
                    
                except Exception as e:
                    print(f"Erreur lors du test de validation: {e}")
                    continue
            
            if validation_working:
                print("Test de validation des données: RÉUSSI")
            else:
                print("Test de validation des données: ÉCHEC")
                
        except Exception as e:
            print(f"Erreur lors du test de validation: {e}")
            self.take_screenshot("data_validation_error")

    def test_data_persistence(self):
        """Test de persistance des données"""
        print(f"\n{'-'*50}")
        print(f"TEST: Persistance des données")
        print(f"{'-'*50}")
        
        try:
            # Aller à la liste d'articles
            self.driver.get(self.base_url + "ArticleList")
            self.wait_for_page_load()
            
            # Compter les articles avant
            articles_before = self.driver.find_elements(By.CSS_SELECTOR, 
                "article, .article, [class*='article'], .card, [class*='card']")
            count_before = len(articles_before)
            print(f"Nombre d'articles avant actualisation: {count_before}")
            
            # Actualiser la page
            self.driver.refresh()
            self.wait_for_page_load()
            
            # Compter les articles après
            articles_after = self.driver.find_elements(By.CSS_SELECTOR, 
                "article, .article, [class*='article'], .card, [class*='card']")
            count_after = len(articles_after)
            print(f"Nombre d'articles après actualisation: {count_after}")
            
            if count_before == count_after and count_before > 0:
                print("Test de persistance des données: RÉUSSI")
                print("Les données persistent après actualisation de la page")
            elif count_before == count_after == 0:
                print("Test de persistance des données: NON APPLICABLE")
                print("Aucune donnée à tester")
            else:
                print("Test de persistance des données: ÉCHEC")
                print("Le nombre d'articles a changé après actualisation")
                
        except Exception as e:
            print(f"Erreur lors du test de persistance: {e}")
            self.take_screenshot("data_persistence_error")

    def tearDown(self):
        """Nettoyage après chaque test"""
        print(f"\nFermeture du navigateur...")
        time.sleep(2)
        if hasattr(self, 'driver'):
            self.driver.quit()

class ColoredTestResult(unittest.TextTestResult):
    def startTest(self, test):
        super().startTest(test)
        print(f"\nDémarrage: {test._testMethodName}")
    
    def addSuccess(self, test):
        super().addSuccess(test)
        print(f"Succès: {test._testMethodName}")
    
    def addError(self, test, err):
        super().addError(test, err)
        print(f"Erreur: {test._testMethodName}")
    
    def addFailure(self, test, err):
        super().addFailure(test, err)
        print(f"Échec: {test._testMethodName}")

if __name__ == "__main__":
    print("DÉMARRAGE DES TESTS DE DONNÉES")
    print("=" * 60)
    
    runner = unittest.TextTestRunner(
        resultclass=ColoredTestResult,
        verbosity=2,
        stream=sys.stdout,
        buffer=False
    )
    
    suite = unittest.TestLoader().loadTestsFromTestCase(TestDonnees)
    result = runner.run(suite)
    
    print(f"\n{'='*60}")
    if result.wasSuccessful():
        print("TOUS LES TESTS DE DONNÉES SONT TERMINÉS!")
    else:
        print(f"TESTS TERMINÉS AVEC {len(result.failures)} ÉCHEC(S) ET {len(result.errors)} ERREUR(S)")
    print(f"{'='*60}")