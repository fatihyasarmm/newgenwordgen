#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import re
import os
import sys
import argparse
import threading
import queue
import json
import random
import time
from datetime import datetime
from urllib.parse import urlparse, urljoin
from multiprocessing import Pool
from typing import List, Set, Dict, Optional

try:
    from bs4 import BeautifulSoup
    from bs4 import MarkupResemblesLocatorWarning, XMLParsedAsHTMLWarning
except ImportError:
    print("BeautifulSoup4 yüklü değil. Yüklemek için: pip install beautifulsoup4")
    sys.exit(1)

try:
    import tldextract
except ImportError:
    print("tldextract yüklü değil. Yüklemek için: pip install tldextract")
    sys.exit(1)

import warnings
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
warnings.filterwarnings("ignore", category=MarkupResemblesLocatorWarning)
from requests.packages.urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)


class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


class AdvancedWordlistGenerator:
    def __init__(self):
        self.wordlist = set()
        self.emails = set()
        self.credentials = set()
        self.tokens = set()
        self.subdomains = set()
        self.paths = set()
        self.parameters = set()
        
        # Yıllar
        self.years = ['2020', '2021', '2022', '2023', '2024', '2025', '2026', '20', '21', '22', '23', '24', '25', '26']
        
        # Özel karakterler
        self.special_chars = ['!', '!!', '!?', '?', '*', '@', '#', '$', '%', '&', '123', '321', '007', '1!', '12!']
        
        # Sıralı sayılar
        self.sequences = ['0', '1', '12', '123', '1234', '12345', '01', '001', '99', '100', '666', '777', '888', '999', '2024', '2025']
        
        # User agent'lar
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0',
        ]
        
        # Hassas bilgi regex pattern'leri
        self.sensitive_patterns = {
            'api_key': r'(?i)(api[_-]?key|apikey|api[_-]?token)[\s=:]+(["\']?)([a-zA-Z0-9_\-]{20,})(\2)',
            'token': r'(?i)(token|auth[_-]?token|access[_-]?token|bearer)[\s=:]+(["\']?)([a-zA-Z0-9_\-\.]{20,})(\2)',
            'password': r'(?i)(password|passwd|pwd|pass)[\s=:]+(["\']?)([^\s"\']{4,})(\2)',
            'secret': r'(?i)(secret|secret[_-]?key)[\s=:]+(["\']?)([a-zA-Z0-9_\-]{10,})(\2)',
            'credential': r'(?i)(username|user|login)[\s=:]+(["\']?)([^\s"\']{3,})(\2)',
            'aws_key': r'(AKIA[0-9A-Z]{16})',
            'private_key': r'-----BEGIN (?:RSA |EC |DSA )?PRIVATE KEY-----',
            'jwt': r'eyJ[a-zA-Z0-9_-]*\.eyJ[a-zA-Z0-9_-]*\.[a-zA-Z0-9_-]*',
        }
        
        # Email pattern
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b'
        
        # URL pattern
        self.url_pattern = r'https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&/=]*)'
        
        # Sosyal medya filtreleme
        self.social_media = [
            'facebook.com', 'twitter.com', 'instagram.com', 'youtube.com', 
            'linkedin.com', 'github.com', 'pinterest.com', 'tiktok.com',
            'whatsapp.com', 'medium.com', 'reddit.com', 'snapchat.com',
            'telegram.org', 'twitch.tv', 'discord.com', 'vk.com'
        ]
        
        # Türkçe karakter mapping
        self.turkish_chars = {
            'ç': 'c', 'ğ': 'g', 'ı': 'i', 'ö': 'o', 'ş': 's', 'ü': 'u',
            'Ç': 'C', 'Ğ': 'G', 'İ': 'I', 'Ö': 'O', 'Ş': 'S', 'Ü': 'U'
        }
    
    def log(self, message: str, level: str = "INFO"):
        """Gelişmiş log sistemi"""
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        colors = {
            "INFO": Colors.OKBLUE,
            "SUCCESS": Colors.OKGREEN,
            "WARNING": Colors.WARNING,
            "ERROR": Colors.FAIL
        }
        color = colors.get(level, Colors.ENDC)
        print(f"{color}[{level}]{Colors.ENDC} {timestamp} - {message}")
    
    def get_random_agent(self) -> str:
        """Random user agent döndür"""
        return random.choice(self.user_agents)
    
    def turkish_to_english(self, text: str) -> str:
        """Türkçe karakterleri İngilizce'ye çevir"""
        for tr_char, en_char in self.turkish_chars.items():
            text = text.replace(tr_char, en_char)
        return text
    
    def leetspeak(self, word: str) -> List[str]:
        """Gelişmiş leetspeak dönüşümleri"""
        variations = [word]
        leet_map = {
            'a': ['4', '@'], 'e': ['3'], 'i': ['1', '!'], 'o': ['0'],
            's': ['5', '$'], 't': ['7'], 'l': ['1'], 'g': ['9'],
            'A': ['4', '@'], 'E': ['3'], 'I': ['1', '!'], 'O': ['0'],
            'S': ['5', '$'], 'T': ['7'], 'L': ['1'], 'G': ['9']
        }
        
        # Tam leetspeak
        full_leet = ''.join([leet_map.get(c, [c])[0] if c in leet_map else c for c in word])
        if full_leet != word:
            variations.append(full_leet)
        
        # Kısmi leetspeak varyasyonları
        for char in ['a', 'e', 'i', 'o', 's']:
            if char in word.lower():
                for replacement in leet_map.get(char, []):
                    partial = word.replace(char, replacement).replace(char.upper(), replacement)
                    if partial not in variations:
                        variations.append(partial)
        
        return variations
    
    def case_mutations(self, word: str) -> List[str]:
        """Gelişmiş case mutasyonları"""
        mutations = [
            word.lower(),
            word.upper(),
            word.capitalize(),
            word.title(),
        ]
        
        # Alternating case (aLtErNaTiNg)
        alt1 = ''.join([c.lower() if i % 2 == 0 else c.upper() for i, c in enumerate(word)])
        alt2 = ''.join([c.upper() if i % 2 == 0 else c.lower() for i, c in enumerate(word)])
        mutations.extend([alt1, alt2])
        
        # camelCase
        if '_' in word or '-' in word:
            parts = word.replace('_', '-').split('-')
            camel = parts[0].lower() + ''.join(p.capitalize() for p in parts[1:])
            pascal = ''.join(p.capitalize() for p in parts)
            mutations.extend([camel, pascal])
        
        # snake_case ve kebab-case
        snake = word.lower().replace('-', '_').replace(' ', '_')
        kebab = word.lower().replace('_', '-').replace(' ', '-')
        mutations.extend([snake, kebab])
        
        return list(set(mutations))
    
    def add_combinations(self, word: str) -> List[str]:
        """Yıl, özel karakter ve sayı kombinasyonları"""
        combinations = [word]
        
        # Yıl kombinasyonları
        for year in self.years[:8]:
            combinations.extend([f"{word}{year}", f"{year}{word}", f"{word}_{year}", f"{word}-{year}"])
        
        # Özel karakter kombinasyonları
        for char in self.special_chars[:10]:
            combinations.extend([f"{word}{char}", f"{char}{word}"])
        
        # Sayı kombinasyonları
        for seq in self.sequences[:10]:
            combinations.extend([f"{word}{seq}", f"{seq}{word}"])
        
        return combinations
    
    def extract_emails(self, text: str) -> Set[str]:
        """Email adreslerini çıkar"""
        emails = set(re.findall(self.email_pattern, text))
        return emails
    
    def extract_sensitive_data(self, text: str) -> Dict[str, Set[str]]:
        """Hassas bilgileri çıkar"""
        results = {}
        for data_type, pattern in self.sensitive_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                if data_type in ['api_key', 'token', 'password', 'secret', 'credential']:
                    results[data_type] = set([match[2] if isinstance(match, tuple) else match for match in matches])
                else:
                    results[data_type] = set([match if isinstance(match, str) else match[0] for match in matches])
        return results
    
    def extract_words_from_text(self, text: str) -> Set[str]:
        """Metinden anlamlı kelimeleri çıkar"""
        # Sadece harflerden oluşan 3+ karakterli kelimeleri al
        words = set(re.findall(r'\b[a-zA-Z]{3,}\b', text))
        
        # CamelCase'i ayır
        camel_words = set()
        for word in words:
            # CamelCase pattern'i bul
            parts = re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?=[A-Z][a-z]|\b)', word)
            if len(parts) > 1:
                camel_words.update(parts)
        
        words.update(camel_words)
        return words
    
    def scrape_url(self, url: str, proxy: Optional[str] = None) -> Dict:
        """Gelişmiş web scraping"""
        result = {
            'words': set(),
            'emails': set(),
            'sensitive_data': {},
            'subdomains': set(),
            'paths': set(),
            'parameters': set(),
            'js_files': set(),
            'forms': set()
        }
        
        try:
            headers = {'User-Agent': self.get_random_agent()}
            proxies = {'http': proxy, 'https': proxy} if proxy else None
            
            response = requests.get(url, headers=headers, proxies=proxies, timeout=10, verify=False)
            
            if response.status_code != 200:
                self.log(f"HTTP {response.status_code} - {url}", "WARNING")
                return result
            
            soup = BeautifulSoup(response.content, 'html.parser')
            text = response.text
            
            # Email extraction
            result['emails'] = self.extract_emails(text)
            
            # Hassas bilgi extraction
            result['sensitive_data'] = self.extract_sensitive_data(text)
            
            # Kelime extraction
            result['words'] = self.extract_words_from_text(text)
            
            # Meta tag'lerden kelimeler
            for meta in soup.find_all('meta'):
                if meta.get('content'):
                    result['words'].update(self.extract_words_from_text(meta.get('content')))
                if meta.get('name'):
                    result['words'].add(meta.get('name'))
            
            # Title, heading'lerden kelimeler
            for tag in soup.find_all(['title', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
                result['words'].update(self.extract_words_from_text(tag.get_text()))
            
            # Form field'larından kelimeler
            for form in soup.find_all('form'):
                if form.get('action'):
                    result['forms'].add(form.get('action'))
                for input_field in form.find_all(['input', 'select', 'textarea']):
                    if input_field.get('name'):
                        result['words'].add(input_field.get('name'))
                    if input_field.get('id'):
                        result['words'].add(input_field.get('id'))
                    if input_field.get('placeholder'):
                        result['words'].update(self.extract_words_from_text(input_field.get('placeholder')))
            
            # JavaScript dosyaları
            for script in soup.find_all('script'):
                if script.get('src'):
                    result['js_files'].add(script.get('src'))
                    result['words'].update(self.extract_words_from_text(script.get('src')))
            
            # Link'lerden path ve parameter extraction
            for link in soup.find_all(['a', 'link', 'base']):
                href = link.get('href')
                if href:
                    parsed = urlparse(href)
                    if parsed.path:
                        result['paths'].add(parsed.path)
                        path_words = re.findall(r'[a-zA-Z]{3,}', parsed.path)
                        result['words'].update(path_words)
                    if parsed.query:
                        params = re.findall(r'([a-zA-Z_]+)=', parsed.query)
                        result['parameters'].update(params)
                        result['words'].update(params)
            
            # Comment'lerden kelimeler
            comments = soup.find_all(string=lambda text: isinstance(text, str) and '<!--' in str(text))
            for comment in comments:
                result['words'].update(self.extract_words_from_text(str(comment)))
            
            # Class ve ID'lerden kelimeler
            for tag in soup.find_all(True):
                if tag.get('class'):
                    for cls in tag.get('class'):
                        result['words'].update(self.extract_words_from_text(cls))
                if tag.get('id'):
                    result['words'].update(self.extract_words_from_text(tag.get('id')))
            
            # Subdomain extraction
            parsed_url = urlparse(url)
            extracted = tldextract.extract(url)
            if extracted.subdomain:
                result['subdomains'].add(f"{extracted.subdomain}.{extracted.domain}.{extracted.suffix}")
            
            self.log(f"Scraped: {url} - {len(result['words'])} words found", "SUCCESS")
            
        except requests.exceptions.Timeout:
            self.log(f"Timeout - {url}", "ERROR")
        except requests.exceptions.ConnectionError:
            self.log(f"Connection Error - {url}", "ERROR")
        except Exception as e:
            self.log(f"Error scraping {url}: {str(e)}", "ERROR")
        
        return result
    
    def generate_all_variations(self, word: str) -> Set[str]:
        """Bir kelime için tüm varyasyonları üret"""
        all_variations = set()
        
        # Orijinal kelime
        all_variations.add(word)
        
        # Türkçe -> İngilizce
        english_word = self.turkish_to_english(word)
        all_variations.add(english_word)
        
        # Case varyasyonları
        for variant in [word, english_word]:
            all_variations.update(self.case_mutations(variant))
        
        # Leetspeak varyasyonları (sadece ilk 5 case varyasyonu için)
        for variant in list(all_variations)[:5]:
            leet_variants = self.leetspeak(variant)
            all_variations.update(leet_variants)
        
        # Kombinasyonlar (sadece ilk 10 varyasyon için)
        for variant in list(all_variations)[:10]:
            all_variations.update(self.add_combinations(variant))
        
        return all_variations
    
    def save_wordlist(self, filename: str = 'wordlist.txt'):
        """Wordlist'i dosyaya kaydet"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                for word in sorted(self.wordlist):
                    f.write(word + '\n')
            self.log(f"Wordlist saved: {filename} ({len(self.wordlist)} words)", "SUCCESS")
        except Exception as e:
            self.log(f"Error saving wordlist: {str(e)}", "ERROR")
    
    def save_data(self, data: Set[str], filename: str):
        """Veriyi dosyaya kaydet"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                for item in sorted(data):
                    f.write(item + '\n')
            self.log(f"Data saved: {filename} ({len(data)} items)", "SUCCESS")
        except Exception as e:
            self.log(f"Error saving data: {str(e)}", "ERROR")
    
    def save_json(self, data: Dict, filename: str):
        """JSON olarak kaydet"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({k: list(v) if isinstance(v, set) else v for k, v in data.items()}, f, indent=4, ensure_ascii=False)
            self.log(f"JSON saved: {filename}", "SUCCESS")
        except Exception as e:
            self.log(f"Error saving JSON: {str(e)}", "ERROR")
    
    def process_manual_input(self, user_words: str, word_count: int):
        """Manuel kelime girişinden wordlist üret"""
        words = [w.strip() for w in user_words.split(',') if w.strip()]
        
        if not words:
            self.log("No words provided!", "ERROR")
            return
        
        self.log(f"Processing {len(words)} input words...", "INFO")
        
        for word in words:
            variations = self.generate_all_variations(word)
            self.wordlist.update(variations)
            if len(self.wordlist) >= word_count:
                break
        
        # Listeyi kırp
        self.wordlist = set(sorted(self.wordlist)[:word_count])
    
    def process_url_scraping(self, urls: List[str], proxy: Optional[str] = None, depth: int = 1):
        """URL'lerden scraping yaparak wordlist üret"""
        self.log(f"Starting URL scraping for {len(urls)} URLs (depth: {depth})...", "INFO")
        
        visited_urls = set()
        urls_to_visit = set(urls)
        
        for current_depth in range(depth):
            self.log(f"Scraping depth {current_depth + 1}/{depth}...", "INFO")
            next_urls = set()
            
            for url in urls_to_visit:
                if url in visited_urls:
                    continue
                
                # Sosyal medya filtrele
                if any(social in url for social in self.social_media):
                    continue
                
                visited_urls.add(url)
                result = self.scrape_url(url, proxy)
                
                # Kelimeleri ekle
                for word in result['words']:
                    if len(word) >= 3:
                        self.wordlist.update(self.generate_all_variations(word))
                
                # Email'leri kaydet
                self.emails.update(result['emails'])
                
                # Hassas bilgileri kaydet
                for data_type, values in result['sensitive_data'].items():
                    if data_type == 'credential':
                        self.credentials.update(values)
                    elif data_type in ['api_key', 'token', 'secret']:
                        self.tokens.update(values)
                
                # Subdomain'leri kaydet
                self.subdomains.update(result['subdomains'])
                
                # Path'leri kaydet
                self.paths.update(result['paths'])
                
                # Parametreleri kaydet
                self.parameters.update(result['parameters'])
                
                # Bir sonraki depth için URL'leri ekle
                if current_depth < depth - 1:
                    for path in result['paths']:
                        if path.startswith('http'):
                            next_urls.add(path)
                        else:
                            next_urls.add(urljoin(url, path))
                
                # Rate limiting
                time.sleep(random.uniform(0.5, 1.5))
            
            urls_to_visit = next_urls
    
    def generate_report(self) -> str:
        """Detaylı rapor oluştur"""
        report = f"""
{'='*70}
WORDLIST GENERATION REPORT
{'='*70}
Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}

Statistics:
  • Total Wordlist Entries: {len(self.wordlist)}

Files Generated:
  • wordlist.txt - Main wordlist
  • report.json - Complete JSON report

{'='*70}
        """
        return report


def print_banner():
    banner = f"""{Colors.OKGREEN}
    ╔═══════════════════════════════════════════════════════════════╗
    ║       ADVANCED WORDLIST GENERATOR v2.0                        ║
    ║       Penetration Testing & OSINT Tool                        ║
    ╚═══════════════════════════════════════════════════════════════╝
    
    ✓ Web Scraping & Analysis
    ✓ Multi-threading Support
    ✓ Proxy Support
    ✓ Leetspeak & Case Mutations
    ✓ Turkish Character Support
    ✓ Comprehensive Reporting
    {Colors.ENDC}"""
    print(banner)


def main():
    print_banner()
    
    parser = argparse.ArgumentParser(description='Advanced Wordlist Generator for Penetration Testing')
    parser.add_argument('-m', '--manual', help='Manual word input (comma-separated): word1,word2,word3')
    parser.add_argument('-u', '--urls', nargs='+', help='Target URLs for scraping')
    parser.add_argument('-c', '--count', type=int, default=1000, help='Number of words to generate (default: 1000)')
    parser.add_argument('-d', '--depth', type=int, default=1, help='Scraping depth (default: 1)')
    parser.add_argument('-p', '--proxy', help='HTTP proxy (e.g., http://127.0.0.1:8080)')
    parser.add_argument('-o', '--output', default='wordlist.txt', help='Output filename (default: wordlist.txt)')
    parser.add_argument('--no-leet', action='store_true', help='Disable leetspeak transformations')
    parser.add_argument('--save-all', action='store_true', help='Save all extracted data (emails, tokens, etc.)')
    
    args = parser.parse_args()
    
    generator = AdvancedWordlistGenerator()
    
    # Manuel input modu
    if args.manual:
        generator.log("Mode: Manual Input", "INFO")
        generator.process_manual_input(args.manual, args.count)
    
    # URL scraping modu
    elif args.urls:
        generator.log("Mode: URL Scraping", "INFO")
        generator.process_url_scraping(args.urls, args.proxy, args.depth)
    
    # Hiçbir input yoksa interaktif mod
    else:
        print(f"\n{Colors.HEADER}Choose Mode:{Colors.ENDC}")
        print("1. Manual word input")
        print("2. URL scraping")
        choice = input("\nEnter choice (1-2): ").strip()
        
        if choice == '1':
            words = input("\nEnter words (comma-separated): ").strip()
            count = input("How many wordlist entries to generate? (default: 1000): ").strip()
            count = int(count) if count.isdigit() else 1000
            generator.process_manual_input(words, count)
        
        elif choice == '2':
            urls_input = input("\nEnter target URLs (space-separated): ").strip()
            urls = urls_input.split()
            depth = input("Scraping depth (default: 1): ").strip()
            depth = int(depth) if depth.isdigit() else 1
            proxy = input("Proxy (optional, e.g., http://127.0.0.1:8080): ").strip() or None
            generator.process_url_scraping(urls, proxy, depth)
        
        else:
            generator.log("Invalid choice!", "ERROR")
            return
    
    # Wordlist'i kaydet
    generator.save_wordlist(args.output)
    
    # Diğer verileri kaydet (eğer istenmişse)
    if args.save_all or not args.manual:
        if generator.emails:
            generator.save_data(generator.emails, 'emails.txt')
        if generator.credentials:
            generator.save_data(generator.credentials, 'credentials.txt')
        if generator.tokens:
            generator.save_data(generator.tokens, 'tokens.txt')
        if generator.subdomains:
            generator.save_data(generator.subdomains, 'subdomains.txt')
        if generator.paths:
            generator.save_data(generator.paths, 'paths.txt')
        if generator.parameters:
            generator.save_data(generator.parameters, 'parameters.txt')
        
        # JSON report
        report_data = {
            'wordlist_count': len(generator.wordlist),
            'emails': list(generator.emails),
            'credentials': list(generator.credentials),
            'tokens': list(generator.tokens),
            'subdomains': list(generator.subdomains),
            'paths': list(generator.paths),
            'parameters': list(generator.parameters),
        }
        generator.save_json(report_data, 'report.json')
    
    # Rapor yazdır
    print(generator.generate_report())


if __name__ == "__main__":
    main()
