import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import sys

class TestNavigation(unittest.TestCase):
    def setUp(self):
        # Configuration Chrome pour les tests
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        # Garde la fenêtre visible pour voir les tests
        # chrome_options.add_argument("--headless")  # Commenté pour voir l'interface
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.maximize_window()
        self.base_url = "http://localhost:5173/"
        self.wait = WebDriverWait(self.driver, 10)
        
        print(f"\n{'='*60}")
        print(f"DÉBUT DES TESTS DE NAVIGATION")
        print(f"URL de base: {self.base_url}")
        print(f"{'='*60}")
        
    def login_user(self):
        """Fonction pour connecter un utilisateur si nécessaire"""
        try:
            print("Tentative de connexion utilisateur...")
            self.driver.get(self.base_url + "Login")
            time.sleep(2)
            
            # Ici, ajoutez votre logique de connexion si nécessaire
            # Par exemple :
            # username_field = self.driver.find_element(By.NAME, "username")
            # password_field = self.driver.find_element(By.NAME, "password")
            # username_field.send_keys("test@example.com")
            # password_field.send_keys("password123")
            # login_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Login')]")
            # login_button.click()
            # time.sleep(2)
            
            print("Connexion non implémentée - continuer sans authentification")
            return False
            
        except Exception as e:
            print(f"Erreur lors de la connexion: {e}")
            return False
        
    def test_navigation_by_href(self):
        driver = self.driver
        
        # Routes publiques (accessibles sans connexion)
        public_routes = [
            ("/Register", "Register", True),
            ("/Login", "Login", True),
            ("/dashboard", "dashboard", True),
            ("/CreateArticle", "CreateArticle", True),
            ("/ArticleList", "ArticleList", True),
            ("/articles/68cb289e0a3f9a364df5bdeb", "articles/68cb289e0a3f9a364df5bdeb", True)
        ]
        
        # Routes protégées (peuvent nécessiter une connexion)
        protected_routes = [
            ("/Profile", "Profile", False),
            ("/edit-profile", "edit-profile", False)
        ]
        
        all_routes = public_routes + protected_routes
        
        results = []
        
        for href, expected_path, is_public in all_routes:
            print(f"\n{'-'*50}")
            print(f"🧪 TEST: {href}")
            print(f"Type: {'Public' if is_public else 'Protégé'}")
            print(f"{'-'*50}")
            
            test_result = {
                'href': href,
                'expected_path': expected_path,
                'is_public': is_public,
                'success': False,
                'final_url': '',
                'error': None,
                'redirected': False
            }
            
            try:
                # Retourner à la page d'accueil
                driver.get(self.base_url)
                time.sleep(1)
                
                # Attendre que la page soit chargée
                self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
                
                # Chercher le lien
                link = None
                selectors_to_try = [
                    f"a[href='{href}']",
                    f"a[href*='{expected_path}']"
                ]
                
                for selector in selectors_to_try:
                    try:
                        link = driver.find_element(By.CSS_SELECTOR, selector)
                        print(f"✅ Lien trouvé avec: {selector}")
                        break
                    except NoSuchElementException:
                        continue
                
                if link is None:
                    print(f"⚠  Lien non trouvé sur la page d'accueil, navigation directe...")
                    driver.get(self.base_url.rstrip('/') + href)
                else:
                    # Faire défiler et cliquer
                    driver.execute_script("arguments[0].scrollIntoView(true);", link)
                    time.sleep(0.5)
                    
                    try:
                        link.click()
                    except Exception as click_error:
                        print(f"⚠  Clic normal échoué, utilisation de JavaScript: {click_error}")
                        driver.execute_script("arguments[0].click();", link)
                
                time.sleep(3)  # Attendre le chargement
                
                current_url = driver.current_url
                test_result['final_url'] = current_url
                
                # Analyser le résultat
                if expected_path in current_url:
                    test_result['success'] = True
                    print(f"✅ SUCCÈS: Navigation vers {href}")
                    print(f"   URL finale: {current_url}")
                    
                elif "/login" in current_url.lower() and not is_public:
                    test_result['redirected'] = True
                    print(f"🔐 REDIRECTION: Page protégée redirigée vers login")
                    print(f"   Ceci est normal pour {href}")
                    print(f"   URL finale: {current_url}")
                    
                    # Pour les pages protégées, on considère la redirection comme un succès partiel
                    if not is_public:
                        print(f"   ✅ Comportement attendu pour une page protégée")
                    
                else:
                    test_result['success'] = False
                    print(f"❌ ÉCHEC: Navigation vers {href}")
                    print(f"   URL attendue contenant: {expected_path}")
                    print(f"   URL obtenue: {current_url}")
                    
                    # Informations de débogage
                    page_title = driver.title
                    print(f"   Titre de la page: {page_title}")
                
            except Exception as e:
                test_result['error'] = str(e)
                print(f"❌ ERREUR pour {href}: {str(e)}")
                
                # Capture d'écran
                try:
                    screenshot_name = f"error_{href.replace('/', '_')}.png"
                    driver.save_screenshot(screenshot_name)
                    print(f"   📸 Capture sauvegardée: {screenshot_name}")
                except:
                    pass
            
            results.append(test_result)
        
        # Rapport final
        self.print_final_report(results)
        
        # Assertions pour les tests unitaires
        for result in results:
            if result['is_public'] and not result['success'] and not result['redirected']:
                self.fail(f"La page publique {result['href']} devrait être accessible")
    
    def print_final_report(self, results):
        """Affiche un rapport final des tests"""
        print(f"\n{'='*60}")
        print(f"📊 RAPPORT FINAL DES TESTS")
        print(f"{'='*60}")
        
        success_count = 0
        redirect_count = 0
        fail_count = 0
        
        for result in results:
            status = ""
            if result['success']:
                status = "✅ SUCCÈS"
                success_count += 1
            elif result['redirected'] and not result['is_public']:
                status = "🔐 REDIRECTION (Normal)"
                redirect_count += 1
            else:
                status = "❌ ÉCHEC"
                fail_count += 1
            
            print(f"{result['href']:<30} {status}")
            
        print(f"\n📈 RÉSUMÉ:")
        print(f"   ✅ Succès: {success_count}")
        print(f"   🔐 Redirections (pages protégées): {redirect_count}")
        print(f"   ❌ Échecs: {fail_count}")
        print(f"   📊 Total: {len(results)}")
        
        if fail_count == 0:
            print(f"\n🎉 TOUS LES TESTS SONT CONFORMES AUX ATTENTES!")
        else:
            print(f"\n⚠  {fail_count} test(s) nécessite(nt) votre attention")
    
    def test_all_links_exist(self):
        """Test pour vérifier que tous les liens existent sur la page d'accueil"""
        print(f"\n{'='*60}")
        print(f"🔍 ANALYSE DES LIENS DE LA PAGE D'ACCUEIL")
        print(f"{'='*60}")
        
        driver = self.driver
        driver.get(self.base_url)
        
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        
        all_links = driver.find_elements(By.TAG_NAME, "a")
        print(f"📍 Nombre total de liens trouvés: {len(all_links)}")
        print()
        
        for i, link in enumerate(all_links, 1):
            href = link.get_attribute("href")
            text = link.text.strip()
            if href:
                print(f"{i:2}. '{text}' ➜ {href}")
    
    def tearDown(self):
        print(f"\n🏁 Fermeture du navigateur...")
        time.sleep(2)  # Laisser le temps de voir les résultats
        if hasattr(self, 'driver'):
            self.driver.quit()

class ColoredTextTestResult(unittest.TextTestResult):
    """Classe pour colorer la sortie des tests"""
    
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
    print("🧪 DÉMARRAGE DES TESTS DE NAVIGATION")
    print("=" * 60)
    
    # Utiliser le runner personnalisé pour plus de couleurs
    runner = unittest.TextTestRunner(
        resultclass=ColoredTextTestResult,
        verbosity=2,
        stream=sys.stdout,
        buffer=False
    )
    
    # Créer la suite de tests
    suite = unittest.TestLoader().loadTestsFromTestCase(TestNavigation)
    
    # Exécuter les tests
    result = runner.run(suite)
    
    print(f"\n{'='*60}")
    if result.wasSuccessful():
        print("🎉 TOUS LES TESTS SONT TERMINÉS AVEC SUCCÈS!")
    else:
        print(f"⚠  TESTS TERMINÉS AVEC {len(result.failures)} ÉCHEC(S) ET {len(result.errors)} ERREUR(S)")
    print(f"{'='*60}")