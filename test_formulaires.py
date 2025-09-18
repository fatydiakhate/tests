import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import sys
from datetime import datetime

class TestFormulaires(unittest.TestCase):
    def setUp(self):
        """Configuration initiale avant chaque test"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        # Gardez le navigateur visible pour voir les tests
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.maximize_window()
        self.base_url = "http://localhost:5173/"
        self.wait = WebDriverWait(self.driver, 10)
        
        # Données de test
        self.test_user = {
            "username": "testuser123",
            "email": "test@example.com",
            "password": "Test123!@#",
            "confirm_password": "Test123!@#",
            "firstname": "John",
            "lastname": "Doe"
        }
        
        print(f"\n{'='*60}")
        print(f"🧪 DÉBUT DES TESTS DE FORMULAIRES")
        print(f"URL de base: {self.base_url}")
        print(f"{'='*60}")

    def wait_for_page_load(self):
        """Attendre que la page soit complètement chargée"""
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(1)

    def take_screenshot(self, name):
        """Prendre une capture d'écran pour débogage"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{name}_{timestamp}.png"
            self.driver.save_screenshot(filename)
            print(f"📸 Capture sauvegardée: {filename}")
            return filename
        except Exception as e:
            print(f"❌ Erreur lors de la capture: {e}")
            return None

    def find_form_elements(self, form_type="register"):
        """Trouver les éléments du formulaire avec plusieurs sélecteurs possibles"""
        elements = {}
        
        if form_type == "register":
            selectors = {
                "username": ["input[name='username']", "input[id='username']", "input[placeholder*='name']"],
                "email": ["input[name='email']", "input[id='email']", "input[type='email']"],
                "password": ["input[name='password']", "input[id='password']", "input[type='password']"],
                "confirm_password": ["input[name='confirmPassword']", "input[name='confirm_password']", "input[id='confirmPassword']"],
                "submit": ["button[type='submit']", "input[type='submit']", "button[contains(text(), 'Register')]", "button[contains(text(), 'Sign')]"]
            }
        elif form_type == "login":
            selectors = {
                "email": ["input[name='email']", "input[id='email']", "input[type='email']"],
                "password": ["input[name='password']", "input[id='password']", "input[type='password']"],
                "submit": ["button[type='submit']", "input[type='submit']", "button[contains(text(), 'Login')]", "button[contains(text(), 'Sign')]"]
            }
        elif form_type == "article":
            selectors = {
                "title": ["input[name='title']", "input[id='title']", "input[placeholder*='title']"],
                "content": ["textarea[name='content']", "textarea[id='content']", "textarea[placeholder*='content']"],
                "category": ["select[name='category']", "select[id='category']", "input[name='category']"],
                "submit": ["button[type='submit']", "input[type='submit']", "button[contains(text(), 'Create')]", "button[contains(text(), 'Publish')]"]
            }
        
        for field, possible_selectors in selectors.items():
            element = None
            for selector in possible_selectors:
                try:
                    if "contains(text()," in selector:
                        # Extraire le texte pour XPath
                        text_part = selector.split("contains(text(), '")[1].split("')")[0]
                        tag_part = selector.split("[")[0]
                        xpath_selector = f"//{tag_part}[contains(text(), '{text_part}')]"
                        element = self.driver.find_element(By.XPATH, xpath_selector)
                    else:
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"✅ {field} trouvé avec: {selector}")
                    break
                except NoSuchElementException:
                    continue
            
            if element is None:
                print(f"⚠  {field} non trouvé")
            
            elements[field] = element
        
        return elements

    def test_register_form_validation(self):
        """Test de validation du formulaire d'inscription"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Validation du formulaire d'inscription")
        print(f"{'-'*50}")
        
        try:
            # Naviguer vers la page d'inscription
            self.driver.get(self.base_url + "Register")
            self.wait_for_page_load()
            
            print("📍 Page d'inscription chargée")
            
            # Trouver les éléments du formulaire
            elements = self.find_form_elements("register")
            
            # Test 1: Soumission avec champs vides
            print("\n🧪 Test 1: Champs vides")
            if elements["submit"]:
                elements["submit"].click()
                time.sleep(2)
                
                # Vérifier les messages d'erreur
                error_messages = self.driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, [class*='error'], [class*='invalid']")
                if error_messages:
                    print("✅ Messages d'erreur détectés pour champs vides")
                    for msg in error_messages[:3]:  # Afficher les 3 premiers
                        print(f"   • {msg.text}")
                else:
                    print("⚠  Aucun message d'erreur visible pour champs vides")
            
            # Test 2: Email invalide
            print("\n🧪 Test 2: Email invalide")
            if elements["email"]:
                elements["email"].clear()
                elements["email"].send_keys("email_invalide")
                if elements["submit"]:
                    elements["submit"].click()
                    time.sleep(2)
                    
                    error_messages = self.driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, [class*='error'], [class*='invalid']")
                    if any("email" in msg.text.lower() for msg in error_messages):
                        print("✅ Validation email invalide fonctionne")
                    else:
                        print("⚠  Validation email invalide non détectée")
            
            # Test 3: Mots de passe non correspondants
            print("\n🧪 Test 3: Mots de passe non correspondants")
            if elements["password"] and elements["confirm_password"]:
                elements["password"].clear()
                elements["password"].send_keys("password123")
                elements["confirm_password"].clear()
                elements["confirm_password"].send_keys("password456")
                
                if elements["submit"]:
                    elements["submit"].click()
                    time.sleep(2)
                    
                    error_messages = self.driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, [class*='error'], [class*='invalid']")
                    if any("password" in msg.text.lower() or "match" in msg.text.lower() for msg in error_messages):
                        print("✅ Validation mots de passe différents fonctionne")
                    else:
                        print("⚠  Validation mots de passe différents non détectée")
            
            # Test 4: Inscription valide
            print("\n🧪 Test 4: Inscription avec données valides")
            self.fill_register_form_valid_data(elements)
            
        except Exception as e:
            print(f"❌ Erreur lors du test d'inscription: {e}")
            self.take_screenshot("register_form_error")

    def fill_register_form_valid_data(self, elements):
        """Remplir le formulaire d'inscription avec des données valides"""
        try:
            if elements["username"]:
                elements["username"].clear()
                elements["username"].send_keys(self.test_user["username"])
            
            if elements["email"]:
                elements["email"].clear()
                elements["email"].send_keys(self.test_user["email"])
                
            if elements["password"]:
                elements["password"].clear()
                elements["password"].send_keys(self.test_user["password"])
                
            if elements["confirm_password"]:
                elements["confirm_password"].clear()
                elements["confirm_password"].send_keys(self.test_user["confirm_password"])
            
            print("✅ Formulaire rempli avec données valides")
            
            # Soumettre le formulaire
            if elements["submit"]:
                current_url = self.driver.current_url
                elements["submit"].click()
                time.sleep(3)
                
                new_url = self.driver.current_url
                if new_url != current_url:
                    print(f"✅ Redirection après inscription: {new_url}")
                    if "login" in new_url.lower() or "dashboard" in new_url.lower():
                        print("✅ Inscription semble réussie (redirection attendue)")
                    else:
                        print("⚠  Redirection inattendue après inscription")
                else:
                    print("⚠  Aucune redirection après inscription")
            
        except Exception as e:
            print(f"❌ Erreur lors du remplissage: {e}")

    def test_login_form_validation(self):
        """Test de validation du formulaire de connexion"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Validation du formulaire de connexion")
        print(f"{'-'*50}")
        
        try:
            # Naviguer vers la page de connexion
            self.driver.get(self.base_url + "Login")
            self.wait_for_page_load()
            
            print("📍 Page de connexion chargée")
            
            # Trouver les éléments du formulaire
            elements = self.find_form_elements("login")
            
            # Test 1: Champs vides
            print("\n🧪 Test 1: Connexion avec champs vides")
            if elements["submit"]:
                elements["submit"].click()
                time.sleep(2)
                
                error_messages = self.driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, [class*='error'], [class*='invalid']")
                if error_messages:
                    print("✅ Messages d'erreur détectés pour champs vides")
                else:
                    print("⚠  Aucun message d'erreur pour champs vides")
            
            # Test 2: Identifiants incorrects
            print("\n🧪 Test 2: Identifiants incorrects")
            if elements["email"]:
                elements["email"].clear()
                elements["email"].send_keys("wrong@email.com")
            
            if elements["password"]:
                elements["password"].clear()
                elements["password"].send_keys("wrongpassword")
            
            if elements["submit"]:
                elements["submit"].click()
                time.sleep(3)
                
                error_messages = self.driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, [class*='error'], [class*='invalid']")
                if error_messages:
                    print("✅ Messages d'erreur pour identifiants incorrects")
                    for msg in error_messages[:2]:
                        print(f"   • {msg.text}")
                else:
                    print("⚠  Aucun message d'erreur pour identifiants incorrects")
            
            # Test 3: Format email invalide
            print("\n🧪 Test 3: Format email invalide")
            if elements["email"]:
                elements["email"].clear()
                elements["email"].send_keys("email_sans_arobase")
            
            if elements["submit"]:
                elements["submit"].click()
                time.sleep(2)
                
                # Vérifier validation HTML5
                is_valid = self.driver.execute_script("return arguments[0].validity.valid;", elements["email"])
                if not is_valid:
                    print("✅ Validation HTML5 email fonctionne")
                else:
                    print("⚠  Validation HTML5 email non détectée")
        
        except Exception as e:
            print(f"❌ Erreur lors du test de connexion: {e}")
            self.take_screenshot("login_form_error")

    def test_create_article_form(self):
        """Test du formulaire de création d'article"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Formulaire de création d'article")
        print(f"{'-'*50}")
        
        try:
            # Naviguer vers la page de création d'article
            self.driver.get(self.base_url + "CreateArticle")
            self.wait_for_page_load()
            
            print("📍 Page de création d'article chargée")
            
            # Vérifier si redirection vers login (page protégée)
            if "/login" in self.driver.current_url.lower():
                print("🔐 Page protégée - redirection vers login détectée")
                print("   Pour tester ce formulaire, une connexion est nécessaire")
                return
            
            # Trouver les éléments du formulaire
            elements = self.find_form_elements("article")
            
            # Test 1: Champs vides
            print("\n🧪 Test 1: Soumission avec champs vides")
            if elements["submit"]:
                elements["submit"].click()
                time.sleep(2)
                
                error_messages = self.driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, [class*='error'], [class*='invalid']")
                if error_messages:
                    print("✅ Validation champs vides fonctionne")
                else:
                    print("⚠  Aucune validation pour champs vides")
            
            # Test 2: Article valide
            print("\n🧪 Test 2: Création d'article valide")
            if elements["title"]:
                elements["title"].clear()
                elements["title"].send_keys("Test Article - " + datetime.now().strftime("%H%M%S"))
            
            if elements["content"]:
                elements["content"].clear()
                elements["content"].send_keys("Contenu de test pour l'article. Ceci est un test automatisé.")
            
            if elements["category"]:
                # Si c'est un select
                if elements["category"].tag_name == "select":
                    from selenium.webdriver.support.ui import Select
                    select = Select(elements["category"])
                    if len(select.options) > 1:
                        select.select_by_index(1)
                        print("✅ Catégorie sélectionnée")
                else:
                    # Si c'est un input
                    elements["category"].send_keys("Test Category")
            
            print("✅ Formulaire d'article rempli")
            
            if elements["submit"]:
                current_url = self.driver.current_url
                elements["submit"].click()
                time.sleep(3)
                
                new_url = self.driver.current_url
                if new_url != current_url:
                    print(f"✅ Redirection après création: {new_url}")
                    if "article" in new_url.lower() or "dashboard" in new_url.lower():
                        print("✅ Article probablement créé avec succès")
                else:
                    # Chercher un message de succès
                    success_messages = self.driver.find_elements(By.CSS_SELECTOR, ".success, .alert-success, [class*='success']")
                    if success_messages:
                        print("✅ Message de succès détecté")
                    else:
                        print("⚠  Aucune confirmation de création")
        
        except Exception as e:
            print(f"❌ Erreur lors du test de création d'article: {e}")
            self.take_screenshot("create_article_error")

    def test_form_accessibility(self):
        """Test d'accessibilité des formulaires"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Accessibilité des formulaires")
        print(f"{'-'*50}")
        
        pages_to_test = [
            ("Register", "/Register"),
            ("Login", "/Login"),
            ("CreateArticle", "/CreateArticle")
        ]
        
        for page_name, page_url in pages_to_test:
            print(f"\n📍 Test accessibilité: {page_name}")
            
            try:
                self.driver.get(self.base_url + page_url.lstrip('/'))
                self.wait_for_page_load()
                
                # Skip si redirection vers login
                if "/login" in self.driver.current_url.lower() and page_url != "/Login":
                    print("🔐 Page protégée - skipping")
                    continue
                
                # Vérifier les labels
                inputs = self.driver.find_elements(By.CSS_SELECTOR, "input, textarea, select")
                labels = self.driver.find_elements(By.TAG_NAME, "label")
                
                print(f"   📝 Inputs trouvés: {len(inputs)}")
                print(f"   🏷  Labels trouvés: {len(labels)}")
                
                # Vérifier les attributs d'accessibilité
                accessible_inputs = 0
                for input_element in inputs:
                    has_label = input_element.get_attribute("id") and \
                               any(label.get_attribute("for") == input_element.get_attribute("id") for label in labels)
                    has_placeholder = input_element.get_attribute("placeholder")
                    has_aria_label = input_element.get_attribute("aria-label")
                    
                    if has_label or has_placeholder or has_aria_label:
                        accessible_inputs += 1
                
                accessibility_score = (accessible_inputs / len(inputs) * 100) if inputs else 100
                print(f"   ♿ Score d'accessibilité: {accessibility_score:.1f}%")
                
                if accessibility_score >= 80:
                    print(f"   ✅ Bonne accessibilité")
                else:
                    print(f"   ⚠  Accessibilité à améliorer")
                
            except Exception as e:
                print(f"   ❌ Erreur test accessibilité {page_name}: {e}")

    def test_form_navigation(self):
        """Test de navigation entre les formulaires"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Navigation entre formulaires")
        print(f"{'-'*50}")
        
        try:
            # Test navigation Register -> Login
            print("\n📍 Register → Login")
            self.driver.get(self.base_url + "Register")
            self.wait_for_page_load()
            
            login_links = self.driver.find_elements(By.XPATH, "//a[contains(text(), 'Login') or contains(text(), 'Sign in') or contains(@href, 'Login')]")
            if login_links:
                login_links[0].click()
                time.sleep(2)
                if "/login" in self.driver.current_url.lower():
                    print("✅ Navigation Register → Login fonctionne")
                else:
                    print("⚠  Navigation Register → Login échouée")
            else:
                print("⚠  Lien vers Login non trouvé sur Register")
            
            # Test navigation Login -> Register
            print("\n📍 Login → Register")
            register_links = self.driver.find_elements(By.XPATH, "//a[contains(text(), 'Register') or contains(text(), 'Sign up') or contains(@href, 'Register')]")
            if register_links:
                register_links[0].click()
                time.sleep(2)
                if "/register" in self.driver.current_url.lower():
                    print("✅ Navigation Login → Register fonctionne")
                else:
                    print("⚠  Navigation Login → Register échouée")
            else:
                print("⚠  Lien vers Register non trouvé sur Login")
        
        except Exception as e:
            print(f"❌ Erreur test navigation: {e}")

    def tearDown(self):
        """Nettoyage après chaque test"""
        print(f"\n🏁 Fermeture du navigateur...")
        time.sleep(2)
        if hasattr(self, 'driver'):
            self.driver.quit()

class ColoredTestResult(unittest.TextTestResult):
    def startTest(self, test):
        super().startTest(test)
        print(f"\n🚀 Démarrage: {test._testMethodName}")
    
    def addSuccess(self, test):
        super().addSuccess(test)
        print(f"✅ Succès: {test._testMethodName}")
    
    def addError(self, test, err):
        super().addError(test, err)
        print(f"💥 Erreur: {test._testMethodName}")
    
    def addFailure(self, test, err):
        super().addFailure(test, err)
        print(f"❌ Échec: {test._testMethodName}")

if __name__ == "__main__":
    print("📋 DÉMARRAGE DES TESTS DE FORMULAIRES")
    print("=" * 60)
    
    # Exécuter avec le runner personnalisé
    runner = unittest.TextTestRunner(
        resultclass=ColoredTestResult,
        verbosity=2,
        stream=sys.stdout,
        buffer=False
    )
    
    # Créer la suite de tests
    suite = unittest.TestLoader().loadTestsFromTestCase(TestFormulaires)
    
    # Exécuter les tests
    result = runner.run(suite)
    
    print(f"\n{'='*60}")
    if result.wasSuccessful():
        print("🎉 TOUS LES TESTS DE FORMULAIRES SONT TERMINÉS!")
    else:
        print(f"⚠  TESTS TERMINÉS AVEC {len(result.failures)} ÉCHEC(S) ET {len(result.errors)} ERREUR(S)")
    print(f"{'='*60}")