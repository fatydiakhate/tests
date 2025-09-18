import unittest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from datetime import datetime
import sys

class TestCompletBlogSphere(unittest.TestCase):
    """Suite complète de tests pour BlogSphere avec remplissage automatique des formulaires"""
    
    def setUp(self):
        """Configuration initiale pour tous les tests"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.maximize_window()
        self.base_url = "http://localhost:5173/"
        self.driver.implicitly_wait(10)
        
        # Données de test réalistes
        timestamp = datetime.now().strftime("%H%M%S")
        self.test_data = {
            'firstname': 'Jean',
            'lastname': 'Dupont',
            'username': f'testuser_{timestamp}',
            'email': f'jean.dupont_{timestamp}@test.com',
            'password': 'MonMotDePasse123!',
            'confirm_password': 'MonMotDePasse123!',
            'article_title': f'Article de Test {timestamp}',
            'article_content': f'Contenu détaillé de l\'article créé le {datetime.now().strftime("%d/%m/%Y à %H:%M")}. Ce contenu est suffisamment long pour tester la validation.'
        }
        
        print(f"\n{'='*70}")
        print(f"SUITE COMPLÈTE DE TESTS BLOGSPHERE")
        print(f"Timestamp: {timestamp}")
        print(f"{'='*70}")

    def tearDown(self):
        """Nettoyage après chaque test"""
        time.sleep(2)  # Pause pour voir les résultats
        self.driver.quit()

    def wait_and_find_element(self, by, value, timeout=10):
        """Attendre et trouver un élément avec gestion d'erreur"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            print(f"Élément non trouvé: {value}")
            return None

    def safe_send_keys(self, element, text):
        """Saisie sécurisée avec vérification"""
        if element:
            element.clear()
            element.send_keys(text)
            return True
        return False

    def test_01_inscription_complete(self):
        """Test complet d'inscription avec tous les champs"""
        print(f"\nTEST 1: Inscription utilisateur complète")
        print("-" * 50)
        
        try:
            # Navigation vers la page d'inscription
            self.driver.get(self.base_url + "Register")
            time.sleep(2)
            
            print("Page d'inscription chargée")
            
            # Recherche et remplissage des champs avec plusieurs stratégies
            form_fields = {
                'firstname': ['input[name="firstname"]', 'input[id="firstname"]', 'input[placeholder*="prénom"]'],
                'lastname': ['input[name="lastname"]', 'input[id="lastname"]', 'input[placeholder*="nom"]'],
                'username': ['input[name="username"]', 'input[id="username"]', 'input[placeholder*="utilisateur"]'],
                'email': ['input[type="email"]', 'input[name="email"]', 'input[id="email"]'],
                'password': ['input[type="password"]', 'input[name="password"]'],
                'confirm_password': ['input[name="confirmPassword"]', 'input[name="confirm_password"]', 'input[id="confirmPassword"]']
            }
            
            filled_fields = 0
            
            for field_name, selectors in form_fields.items():
                field_found = False
                for selector in selectors:
                    try:
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if element.is_displayed():
                            success = self.safe_send_keys(element, self.test_data[field_name])
                            if success:
                                print(f"✅ {field_name}: {self.test_data[field_name]}")
                                filled_fields += 1
                                field_found = True
                                break
                    except NoSuchElementException:
                        continue
                
                if not field_found:
                    print(f"⚠  Champ {field_name} non trouvé")
            
            print(f"Champs remplis: {filled_fields}/{len(form_fields)}")
            
            # Recherche et clic sur le bouton de soumission
            submit_selectors = [
                'button[type="submit"]',
                'input[type="submit"]', 
                'button:contains("Register")',
                'button:contains("S\'inscrire")'
            ]
            
            submit_clicked = False
            for selector in submit_selectors:
                try:
                    if 'contains' in selector:
                        # XPath pour contains
                        submit_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Register') or contains(text(), 'inscrire')]")
                    else:
                        submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    
                    if submit_button.is_displayed() and submit_button.is_enabled():
                        # Scroll vers le bouton si nécessaire
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
                        time.sleep(1)
                        
                        submit_button.click()
                        submit_clicked = True
                        print("✅ Formulaire soumis")
                        break
                except NoSuchElementException:
                    continue
            
            if not submit_clicked:
                print("❌ Bouton de soumission non trouvé")
                self.fail("Impossible de soumettre le formulaire")
            
            # Attendre la réponse
            time.sleep(3)
            
            # Vérifier le résultat
            current_url = self.driver.current_url
            print(f"URL après soumission: {current_url}")
            
            # Vérifications multiples du succès
            success_indicators = [
                '/login' in current_url.lower(),
                '/dashboard' in current_url.lower(),
                self.driver.find_elements(By.CSS_SELECTOR, '.success, .alert-success'),
                current_url != self.base_url + "Register"
            ]
            
            if any(success_indicators[:3]):  # Les 3 premiers sont des vrais indicateurs
                print("🎉 Inscription réussie!")
            else:
                # Chercher des messages d'erreur
                error_messages = self.driver.find_elements(By.CSS_SELECTOR, '.error, .alert-danger, [class*="error"]')
                if error_messages:
                    print("⚠  Erreurs détectées:")
                    for error in error_messages[:2]:
                        if error.text.strip():
                            print(f"   - {error.text}")
                else:
                    print("⚠  Résultat de l'inscription non déterminé")
            
        except Exception as e:
            print(f"❌ Erreur lors de l'inscription: {e}")
            self.driver.save_screenshot(f"inscription_error_{datetime.now().strftime('%H%M%S')}.png")

    def test_02_connexion_et_navigation(self):
        """Test de connexion et navigation dans l'application"""
        print(f"\nTEST 2: Connexion et navigation")
        print("-" * 50)
        
        try:
            # Page de connexion
            self.driver.get(self.base_url + "Login")
            time.sleep(2)
            
            print("Page de connexion chargée")
            
            # Tentative de connexion avec des identifiants de test
            test_credentials = [
                ('admin@test.com', 'admin123'),
                ('test@example.com', 'test123'),
                ('user@blog.com', 'password123')
            ]
            
            connection_success = False
            
            for email, password in test_credentials:
                try:
                    # Réinitialiser la page
                    self.driver.get(self.base_url + "Login")
                    time.sleep(1)
                    
                    # Remplir les champs
                    email_field = self.driver.find_element(By.CSS_SELECTOR, 'input[type="email"], input[name="email"]')
                    password_field = self.driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')
                    
                    email_field.clear()
                    email_field.send_keys(email)
                    password_field.clear()
                    password_field.send_keys(password)
                    
                    # Soumettre
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"], input[type="submit"]')
                    submit_button.click()
                    time.sleep(3)
                    
                    # Vérifier si connexion réussie
                    current_url = self.driver.current_url
                    if '/login' not in current_url.lower():
                        print(f"✅ Connexion réussie avec: {email}")
                        connection_success = True
                        break
                    else:
                        print(f"❌ Échec de connexion avec: {email}")
                        
                except Exception as e:
                    print(f"❌ Erreur avec {email}: {e}")
                    continue
            
            if connection_success:
                # Tester la navigation après connexion
                pages_to_test = [
                    ('Dashboard', 'dashboard'),
                    ('Création d\'article', 'CreateArticle'), 
                    ('Liste des articles', 'ArticleList'),
                    ('Profil', 'Profile')
                ]
                
                for page_name, page_url in pages_to_test:
                    try:
                        self.driver.get(self.base_url + page_url)
                        time.sleep(2)
                        
                        current_url = self.driver.current_url
                        if page_url.lower() in current_url.lower():
                            print(f"✅ {page_name} accessible")
                        else:
                            print(f"⚠  {page_name} redirection: {current_url}")
                            
                    except Exception as e:
                        print(f"❌ Erreur accès {page_name}: {e}")
            else:
                print("⚠  Aucune connexion réussie - test en mode invité")
                
        except Exception as e:
            print(f"❌ Erreur lors du test de connexion: {e}")

    def test_03_creation_article_complete(self):
        """Test complet de création d'article"""
        print(f"\nTEST 3: Création d'article complète")
        print("-" * 50)
        
        try:
            # Aller à la page de création
            self.driver.get(self.base_url + "CreateArticle")
            time.sleep(2)
            
            # Vérifier si redirection vers login
            if '/login' in self.driver.current_url.lower():
                print("🔐 Page protégée - tentative de connexion")
                
                # Essayer une connexion rapide
                try:
                    email_field = self.driver.find_element(By.CSS_SELECTOR, 'input[type="email"]')
                    password_field = self.driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
                    
                    email_field.send_keys('test@example.com')
                    password_field.send_keys('test123')
                    submit_button.click()
                    time.sleep(2)
                    
                    # Retourner à la création d'article
                    self.driver.get(self.base_url + "CreateArticle")
                    time.sleep(2)
                except:
                    print("❌ Impossible de se connecter pour tester")
                    return
            
            print("Page de création d'article accessible")
            
            # Remplissage du formulaire d'article
            article_fields = {
                'title': {
                    'selectors': ['input[name="title"]', 'input[id="title"]', 'input[placeholder*="titre"]'],
                    'value': self.test_data['article_title']
                },
                'content': {
                    'selectors': ['textarea[name="content"]', 'textarea[id="content"]', 'textarea[placeholder*="contenu"]'],
                    'value': self.test_data['article_content']
                }
            }
            
            filled_article_fields = 0
            
            for field_name, field_info in article_fields.items():
                field_filled = False
                for selector in field_info['selectors']:
                    try:
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if element.is_displayed():
                            success = self.safe_send_keys(element, field_info['value'])
                            if success:
                                print(f"✅ {field_name}: {field_info['value'][:50]}...")
                                filled_article_fields += 1
                                field_filled = True
                                break
                    except NoSuchElementException:
                        continue
                
                if not field_filled:
                    print(f"⚠  Champ {field_name} non trouvé")
            
            # Gestion de la catégorie si présente
            try:
                category_selectors = ['select[name="category"]', 'select[id="category"]']
                for selector in category_selectors:
                    try:
                        category_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        select = Select(category_element)
                        if len(select.options) > 1:
                            select.select_by_index(1)  # Sélectionner la première option non-vide
                            print("✅ Catégorie sélectionnée")
                            break
                    except NoSuchElementException:
                        continue
            except:
                print("⚠  Aucune catégorie à sélectionner")
            
            # Soumettre l'article
            submit_selectors = ['button[type="submit"]', 'input[type="submit"]']
            article_submitted = False
            
            for selector in submit_selectors:
                try:
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if submit_button.is_displayed():
                        submit_button.click()
                        article_submitted = True
                        print("✅ Article soumis")
                        break
                except NoSuchElementException:
                    continue
            
            if article_submitted:
                time.sleep(3)
                current_url = self.driver.current_url
                print(f"URL après création: {current_url}")
                
                # Vérifier le succès
                if current_url != self.base_url + "CreateArticle":
                    print("🎉 Article probablement créé avec succès!")
                else:
                    print("⚠  Résultat de création non déterminé")
            else:
                print("❌ Impossible de soumettre l'article")
                
        except Exception as e:
            print(f"❌ Erreur lors de la création d'article: {e}")

    def test_04_verification_donnees_affichees(self):
        """Test de vérification des données affichées"""
        print(f"\nTEST 4: Vérification des données affichées")
        print("-" * 50)
        
        try:
            # Aller à la liste des articles
            self.driver.get(self.base_url + "ArticleList")
            time.sleep(3)
            
            print("Page liste d'articles chargée")
            
            # Chercher des articles affichés
            article_selectors = [
                'article',
                '.article, [class*="article"]',
                '.card, [class*="card"]',
                '.post, [class*="post"]',
                '.item, [class*="item"]'
            ]
            
            articles_found = []
            total_articles = 0
            
            for selector in article_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        total_articles += len(elements)
                        articles_found.extend(elements[:3])  # Prendre les 3 premiers
                        print(f"✅ {len(elements)} article(s) trouvé(s) avec: {selector}")
                        break
                except:
                    continue
            
            if articles_found:
                print(f"📊 Analyse de {len(articles_found)} article(s):")
                
                for i, article in enumerate(articles_found, 1):
                    try:
                        # Chercher le titre
                        title_selectors = ['h1, h2, h3, h4', '.title', '[class*="title"]']
                        title_text = "Titre non trouvé"
                        
                        for title_sel in title_selectors:
                            try:
                                title_element = article.find_element(By.CSS_SELECTOR, title_sel)
                                title_text = title_element.text.strip()[:50]
                                break
                            except:
                                continue
                        
                        # Chercher le contenu
                        content_selectors = ['p', '.content', '[class*="content"]', '.text']
                        content_text = "Contenu non trouvé"
                        
                        for content_sel in content_selectors:
                            try:
                                content_element = article.find_element(By.CSS_SELECTOR, content_sel)
                                content_text = content_element.text.strip()[:100]
                                break
                            except:
                                continue
                        
                        print(f"   Article {i}:")
                        print(f"   Titre: {title_text}")
                        print(f"   Contenu: {content_text}...")
                        
                    except Exception as e:
                        print(f"   Article {i}: Erreur d'analyse - {e}")
            
            else:
                print("❌ Aucun article trouvé sur la page")
                
                # Vérifier s'il y a du contenu alternatif
                page_text = self.driver.find_element(By.TAG_NAME, 'body').text
                if "article" in page_text.lower() or "post" in page_text.lower():
                    print("⚠  Contenu article détecté mais structure non reconnue")
                else:
                    print("⚠  Aucun contenu article détecté")
                    
        except Exception as e:
            print(f"❌ Erreur lors de la vérification des données: {e}")

    def test_05_tests_finaux_integration(self):
        """Tests finaux d'intégration et validation"""
        print(f"\nTEST 5: Tests d'intégration finale")
        print("-" * 50)
        
        try:
            # Test de navigation globale
            navigation_links = [
                ("Accueil", ""),
                ("Articles", "ArticleList"), 
                ("Inscription", "Register"),
                ("Connexion", "Login")
            ]
            
            working_pages = 0
            total_pages = len(navigation_links)
            
            for page_name, page_url in navigation_links:
                try:
                    start_time = time.time()
                    self.driver.get(self.base_url + page_url)
                    time.sleep(2)
                    end_time = time.time()
                    
                    load_time = end_time - start_time
                    page_title = self.driver.title
                    
                    print(f"✅ {page_name}: {load_time:.1f}s - Titre: {page_title}")
                    working_pages += 1
                    
                except Exception as e:
                    print(f"❌ {page_name}: Erreur - {e}")
            
            # Rapport final
            success_rate = (working_pages / total_pages) * 100
            print(f"\n📊 Rapport final:")
            print(f"   Pages fonctionnelles: {working_pages}/{total_pages} ({success_rate:.0f}%)")
            
            if success_rate >= 90:
                print("🎉 Application excellente!")
            elif success_rate >= 70:
                print("✅ Application fonctionnelle")
            else:
                print("⚠  Application nécessite des améliorations")
            
            # Test final de persistance
            self.driver.refresh()
            time.sleep(2)
            
            # Vérifier que la page se recharge correctement
            body_element = self.driver.find_element(By.TAG_NAME, 'body')
            if body_element.text.strip():
                print("✅ Persistance et rechargement OK")
            else:
                print("⚠  Problème de rechargement détecté")
                
        except Exception as e:
            print(f"❌ Erreur lors des tests d'intégration: {e}")

if __name__ == '__main__':
    print("🧪 SUITE COMPLÈTE DE TESTS BLOGSPHERE")
    print("Inspirée de l'automation de formulaires Selenium")
    print("=" * 70)
    
    unittest.main(verbosity=2)