import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import sys
from datetime import datetime

class TestInterface(unittest.TestCase):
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
        
        print(f"\n{'='*60}")
        print(f"DÉBUT DES TESTS D'INTERFACE")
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
            filename = f"interface_test_{name}_{timestamp}.png"
            self.driver.save_screenshot(filename)
            print(f"📸 Capture sauvegardée: {filename}")
            return filename
        except Exception as e:
            print(f"❌ Erreur lors de la capture: {e}")
            return None

    def test_page_loading_performance(self):
        """Test de performance de chargement des pages"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Performance de chargement")
        print(f"{'-'*50}")
        
        pages_to_test = [
            ("Accueil", ""),
            ("Register", "Register"),
            ("Login", "Login"),
            ("ArticleList", "ArticleList"),
            ("Dashboard", "dashboard"),
            ("CreateArticle", "CreateArticle")
        ]
        
        loading_results = []
        
        for page_name, page_url in pages_to_test:
            try:
                start_time = time.time()
                
                self.driver.get(self.base_url + page_url)
                self.wait_for_page_load()
                
                # Attendre que la page soit complètement rendue
                self.wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")
                
                end_time = time.time()
                loading_time = end_time - start_time
                
                loading_results.append({
                    'page': page_name,
                    'time': loading_time,
                    'status': 'success'
                })
                
                print(f"📍 {page_name}: {loading_time:.2f}s")
                
                if loading_time > 5:
                    print(f"   ⚠  Temps de chargement élevé")
                elif loading_time < 2:
                    print(f"   ✅ Chargement rapide")
                else:
                    print(f"   ✅ Chargement acceptable")
                    
            except Exception as e:
                loading_results.append({
                    'page': page_name,
                    'time': 0,
                    'status': 'error',
                    'error': str(e)
                })
                print(f"❌ Erreur lors du chargement de {page_name}: {e}")
        
        # Calcul de la moyenne
        successful_loads = [r for r in loading_results if r['status'] == 'success']
        if successful_loads:
            avg_time = sum(r['time'] for r in successful_loads) / len(successful_loads)
            print(f"\n📊 Temps moyen de chargement: {avg_time:.2f}s")
            
            if avg_time < 2:
                print("🎉 Performance excellent")
            elif avg_time < 3:
                print("✅ Performance bonne")
            else:
                print("⚠  Performance à améliorer")

    def test_responsive_design(self):
        """Test du design responsive"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Design responsive")
        print(f"{'-'*50}")
        
        # Différentes tailles d'écran à tester
        screen_sizes = [
            ("Desktop", 1920, 1080),
            ("Laptop", 1366, 768),
            ("Tablet", 768, 1024),
            ("Mobile", 375, 667)
        ]
        
        for device_name, width, height in screen_sizes:
            print(f"\n📱 Test sur {device_name} ({width}x{height})")
            
            try:
                # Changer la taille de la fenêtre
                self.driver.set_window_size(width, height)
                time.sleep(1)
                
                # Tester la page d'accueil
                self.driver.get(self.base_url)
                self.wait_for_page_load()
                
                # Vérifier que les éléments principaux sont visibles
                elements_to_check = [
                    ("Navigation", "nav, .nav, [class*='nav'], header"),
                    ("Contenu principal", "main, .main, [class*='main'], .content"),
                    ("Liens", "a")
                ]
                
                responsive_issues = []
                
                for element_name, selector in elements_to_check:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if elements:
                            # Vérifier si l'élément est visible
                            first_element = elements[0]
                            if first_element.is_displayed():
                                # Vérifier la taille
                                size = first_element.size
                                location = first_element.location
                                
                                # Vérifier si l'élément dépasse la largeur de l'écran
                                if location['x'] + size['width'] > width:
                                    responsive_issues.append(f"{element_name} dépasse la largeur")
                                
                                print(f"   ✅ {element_name} visible")
                            else:
                                responsive_issues.append(f"{element_name} non visible")
                        else:
                            responsive_issues.append(f"{element_name} non trouvé")
                    except Exception as e:
                        responsive_issues.append(f"{element_name}: {str(e)}")
                
                # Vérifier le scroll horizontal (signe de problème responsive)
                page_width = self.driver.execute_script("return document.body.scrollWidth")
                if page_width > width + 50:  # Marge de 50px
                    responsive_issues.append("Scroll horizontal détecté")
                
                if responsive_issues:
                    print(f"   ⚠  Problèmes détectés:")
                    for issue in responsive_issues[:3]:  # Limiter à 3 pour la lisibilité
                        print(f"      - {issue}")
                else:
                    print(f"   ✅ Aucun problème détecté")
                    
            except Exception as e:
                print(f"   ❌ Erreur lors du test {device_name}: {e}")
        
        # Remettre la taille normale
        self.driver.maximize_window()

    def test_navigation_usability(self):
        """Test de l'utilisabilité de la navigation"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Utilisabilité de la navigation")
        print(f"{'-'*50}")
        
        try:
            self.driver.get(self.base_url)
            self.wait_for_page_load()
            
            # Chercher la navigation principale
            nav_selectors = [
                "nav",
                ".nav, [class*='nav']", 
                "header nav",
                ".navbar, [class*='navbar']",
                ".menu, [class*='menu']"
            ]
            
            navigation_found = False
            nav_element = None
            
            for selector in nav_selectors:
                try:
                    nav_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"📍 Navigation trouvée avec: {selector}")
                    navigation_found = True
                    break
                except NoSuchElementException:
                    continue
            
            if navigation_found and nav_element:
                # Analyser les liens de navigation
                nav_links = nav_element.find_elements(By.TAG_NAME, "a")
                print(f"📊 Nombre de liens de navigation: {len(nav_links)}")
                
                # Tester les liens de navigation
                working_links = 0
                broken_links = 0
                
                for i, link in enumerate(nav_links[:5]):  # Tester les 5 premiers
                    try:
                        link_text = link.text.strip()
                        link_href = link.get_attribute("href")
                        
                        if link_text and link_href:
                            print(f"   Lien {i+1}: '{link_text}' -> {link_href}")
                            
                            # Vérifier si le lien est cliquable
                            if link.is_enabled() and link.is_displayed():
                                # Tester le hover effect
                                ActionChains(self.driver).move_to_element(link).perform()
                                time.sleep(0.5)
                                
                                working_links += 1
                                print(f"      ✅ Lien fonctionnel")
                            else:
                                broken_links += 1
                                print(f"      ❌ Lien non cliquable")
                    except Exception as e:
                        broken_links += 1
                        print(f"      ❌ Erreur: {e}")
                
                # Évaluation de la navigation
                if working_links > broken_links:
                    print(f"✅ Navigation fonctionnelle ({working_links}/{working_links+broken_links} liens OK)")
                else:
                    print(f"⚠  Problèmes de navigation ({broken_links} liens cassés)")
            
            else:
                print("⚠  Aucune navigation principale détectée")
                # Chercher des liens alternatifs
                all_links = self.driver.find_elements(By.TAG_NAME, "a")
                if all_links:
                    print(f"📍 {len(all_links)} liens trouvés sur la page")
                else:
                    print("❌ Aucun lien trouvé sur la page")
                    
        except Exception as e:
            print(f"❌ Erreur lors du test de navigation: {e}")
            self.take_screenshot("navigation_error")

    def test_form_usability(self):
        """Test de l'utilisabilité des formulaires"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Utilisabilité des formulaires")
        print(f"{'-'*50}")
        
        forms_to_test = [
            ("Register", "Register"),
            ("Login", "Login"),
            ("CreateArticle", "CreateArticle")
        ]
        
        for form_name, form_url in forms_to_test:
            print(f"\n📋 Test du formulaire: {form_name}")
            
            try:
                self.driver.get(self.base_url + form_url)
                self.wait_for_page_load()
                
                # Skip si redirection vers login
                if "/login" in self.driver.current_url.lower() and form_url != "Login":
                    print("🔐 Page protégée - skipping")
                    continue
                
                # Chercher le formulaire
                forms = self.driver.find_elements(By.TAG_NAME, "form")
                inputs = self.driver.find_elements(By.CSS_SELECTOR, "input, textarea, select")
                labels = self.driver.find_elements(By.TAG_NAME, "label")
                buttons = self.driver.find_elements(By.CSS_SELECTOR, "button, input[type='submit']")
                
                print(f"   📊 Formulaires: {len(forms)}")
                print(f"   📊 Champs de saisie: {len(inputs)}")
                print(f"   📊 Labels: {len(labels)}")
                print(f"   📊 Boutons: {len(buttons)}")
                
                # Tests d'utilisabilité
                usability_score = 0
                max_score = 5
                
                # 1. Présence de labels
                if len(labels) >= len(inputs) * 0.8:  # 80% des inputs ont des labels
                    usability_score += 1
                    print("   ✅ Labels appropriés")
                else:
                    print("   ⚠  Labels insuffisants")
                
                # 2. Placeholders pour les inputs
                inputs_with_placeholder = sum(1 for inp in inputs if inp.get_attribute("placeholder"))
                if inputs_with_placeholder >= len(inputs) * 0.5:
                    usability_score += 1
                    print("   ✅ Placeholders présents")
                else:
                    print("   ⚠  Placeholders manquants")
                
                # 3. Bouton de soumission visible
                submit_buttons = [btn for btn in buttons if btn.get_attribute("type") == "submit" or "submit" in btn.get_attribute("class").lower()]
                if submit_buttons and any(btn.is_displayed() for btn in submit_buttons):
                    usability_score += 1
                    print("   ✅ Bouton de soumission visible")
                else:
                    print("   ⚠  Bouton de soumission manquant")
                
                # 4. Test de focus (tabulation)
                if inputs:
                    try:
                        first_input = inputs[0]
                        first_input.click()
                        if first_input == self.driver.switch_to.active_element:
                            usability_score += 1
                            print("   ✅ Focus fonctionnel")
                        else:
                            print("   ⚠  Problème de focus")
                    except:
                        print("   ⚠  Impossible de tester le focus")
                
                # 5. Responsive du formulaire
                form_width = 0
                if forms:
                    form_width = forms[0].size['width']
                window_width = self.driver.get_window_size()['width']
                
                if form_width <= window_width * 0.9:  # Le form ne dépasse pas 90% de la largeur
                    usability_score += 1
                    print("   ✅ Formulaire responsive")
                else:
                    print("   ⚠  Formulaire trop large")
                
                # Score final
                usability_percentage = (usability_score / max_score) * 100
                print(f"   📊 Score d'utilisabilité: {usability_percentage:.0f}% ({usability_score}/{max_score})")
                
                if usability_percentage >= 80:
                    print("   🎉 Excellente utilisabilité")
                elif usability_percentage >= 60:
                    print("   ✅ Bonne utilisabilité")
                else:
                    print("   ⚠  Utilisabilité à améliorer")
                    
            except Exception as e:
                print(f"   ❌ Erreur lors du test de {form_name}: {e}")

    def test_color_contrast(self):
        """Test basique du contraste des couleurs"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Contraste des couleurs")
        print(f"{'-'*50}")
        
        try:
            self.driver.get(self.base_url)
            self.wait_for_page_load()
            
            # Éléments à vérifier pour le contraste
            elements_to_check = [
                ("Liens", "a"),
                ("Boutons", "button"),
                ("Titres", "h1, h2, h3, h4, h5, h6"),
                ("Paragraphes", "p")
            ]
            
            contrast_issues = []
            
            for element_type, selector in elements_to_check:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        # Prendre le premier élément visible
                        for element in elements[:3]:  # Tester les 3 premiers
                            if element.is_displayed():
                                # Récupérer les couleurs CSS
                                color = element.value_of_css_property('color')
                                background_color = element.value_of_css_property('background-color')
                                
                                # Conversion basique pour détecter les problèmes évidents
                                if color and background_color:
                                    # Détecter les couleurs très claires sur très claires ou très sombres sur très sombres
                                    if ('rgb(255, 255, 255)' in color and 'rgba(0, 0, 0, 0)' in background_color) or \
                                       ('rgb(0, 0, 0)' in color and 'rgb(0, 0, 0)' in background_color):
                                        contrast_issues.append(f"{element_type}: Contraste potentiellement faible")
                                
                                print(f"   {element_type}: couleur={color[:20]}...")
                                break
                except Exception as e:
                    print(f"   ⚠  Impossible d'analyser {element_type}: {e}")
            
            if contrast_issues:
                print(f"\n⚠  Problèmes de contraste détectés:")
                for issue in contrast_issues:
                    print(f"   - {issue}")
            else:
                print("\n✅ Aucun problème de contraste évident détecté")
                
        except Exception as e:
            print(f"❌ Erreur lors du test de contraste: {e}")

    def test_interactive_elements(self):
        """Test des éléments interactifs"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Éléments interactifs")
        print(f"{'-'*50}")
        
        try:
            self.driver.get(self.base_url)
            self.wait_for_page_load()
            
            # Types d'éléments interactifs à tester
            interactive_elements = [
                ("Liens", "a[href]"),
                ("Boutons", "button, input[type='button'], input[type='submit']"),
                ("Champs de saisie", "input, textarea"),
                ("Éléments cliquables", "[onclick], [role='button']")
            ]
            
            total_interactive = 0
            functional_interactive = 0
            
            for element_type, selector in interactive_elements:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        print(f"\n   📊 {element_type}: {len(elements)} trouvé(s)")
                        
                        # Tester les premiers éléments
                        for i, element in enumerate(elements[:3]):
                            total_interactive += 1
                            
                            if element.is_displayed() and element.is_enabled():
                                try:
                                    # Test de hover
                                    ActionChains(self.driver).move_to_element(element).perform()
                                    time.sleep(0.2)
                                    
                                    # Vérifier les changements de style au hover (basique)
                                    cursor_style = element.value_of_css_property('cursor')
                                    
                                    if cursor_style == 'pointer' or element.tag_name in ['button', 'a']:
                                        functional_interactive += 1
                                        print(f"      ✅ Élément {i+1} interactif")
                                    else:
                                        print(f"      ⚠  Élément {i+1} peut-être non interactif")
                                        
                                except Exception as e:
                                    print(f"      ❌ Erreur test élément {i+1}: {e}")
                            else:
                                print(f"      ⚠  Élément {i+1} non visible/activé")
                    else:
                        print(f"   📊 {element_type}: 0 trouvé")
                        
                except Exception as e:
                    print(f"   ❌ Erreur lors du test {element_type}: {e}")
            
            # Score d'interactivité
            if total_interactive > 0:
                interactivity_score = (functional_interactive / total_interactive) * 100
                print(f"\n📊 Score d'interactivité: {interactivity_score:.0f}% ({functional_interactive}/{total_interactive})")
                
                if interactivity_score >= 80:
                    print("🎉 Excellente interactivité")
                elif interactivity_score >= 60:
                    print("✅ Bonne interactivité")
                else:
                    print("⚠  Interactivité à améliorer")
            else:
                print("\n⚠  Aucun élément interactif détecté")
                
        except Exception as e:
            print(f"❌ Erreur lors du test d'interactivité: {e}")
            self.take_screenshot("interactive_error")

    def test_error_handling_ui(self):
        """Test de l'affichage des erreurs dans l'interface"""
        print(f"\n{'-'*50}")
        print(f"🧪 TEST: Gestion des erreurs UI")
        print(f"{'-'*50}")
        
        try:
            # Tester sur la page de connexion avec des données invalides
            self.driver.get(self.base_url + "Login")
            self.wait_for_page_load()
            
            print("Test des messages d'erreur sur le formulaire de connexion")
            
            # Chercher les champs
            try:
                email_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='email'], input[name='email']")
                password_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='password']")
                submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                
                # Soumettre avec des données invalides
                email_field.send_keys("invalid_email")
                password_field.send_keys("wrong")
                submit_button.click()
                time.sleep(2)
                
                # Chercher les messages d'erreur
                error_selectors = [
                    ".error, [class*='error']",
                    ".alert-danger, [class*='alert-danger']",
                    ".invalid, [class*='invalid']",
                    ".text-danger, [class*='danger']",
                    "[role='alert']"
                ]
                
                errors_found = False
                for selector in error_selectors:
                    error_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    visible_errors = [e for e in error_elements if e.is_displayed() and e.text.strip()]
                    
                    if visible_errors:
                        errors_found = True
                        print(f"✅ Messages d'erreur détectés avec: {selector}")
                        for error in visible_errors[:2]:
                            print(f"   Message: {error.text[:50]}...")
                        break
                
                if not errors_found:
                    print("⚠  Aucun message d'erreur visible")
                    
                    # Vérifier la validation HTML5
                    email_valid = self.driver.execute_script("return arguments[0].validity.valid;", email_field)
                    if not email_valid:
                        print("✅ Validation HTML5 active")
                    else:
                        print("❌ Aucune validation détectée")
                
            except NoSuchElementException as e:
                print(f"⚠  Impossible de tester - éléments manquants: {e}")
                
        except Exception as e:
            print(f"❌ Erreur lors du test de gestion d'erreurs: {e}")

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
    print("🖥  DÉMARRAGE DES TESTS D'INTERFACE")
    print("=" * 60)
    
    runner = unittest.TextTestRunner(
        resultclass=ColoredTestResult,
        verbosity=2,
        stream=sys.stdout,
        buffer=False
    )
    
    suite = unittest.TestLoader().loadTestsFromTestCase(TestInterface)
    result = runner.run(suite)
    
    print(f"\n{'='*60}")
    if result.wasSuccessful():
        print("🎉 TOUS LES TESTS D'INTERFACE SONT TERMINÉS!")
    else:
        print(f"⚠  TESTS TERMINÉS AVEC {len(result.failures)} ÉCHEC(S) ET {len(result.errors)} ERREUR(S)")
    print(f"{'='*60}")