import requests
from bs4 import BeautifulSoup
import re
import os
import time
from urllib.parse import urljoin, urlparse
import collections  

# --- CẤU HÌNH ---
START_URL = "https://en.wikipedia.org/wiki/Hanoi"
DOMAIN_NAME = "vi.wikipedia.org"
OUTPUT_DIR = "hanoi_data_spider"
MAX_PAGES_TO_CRAWL = 500 # Giới hạn tổng số trang (để không chạy quá lâu)
MAX_DEPTH = 2           

# --- Nơi lưu trữ ---
os.makedirs(OUTPUT_DIR, exist_ok=True)
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}
# Hàng đợi giờ dùng deque để lưu (url, depth)
queue = collections.deque([(START_URL, 0)]) # (URL, Độ sâu bắt đầu là 0)
visited = set() # Set vẫn chỉ lưu URL

def clean_filename(url):
    """ Tạo tên file an toàn từ URL """
    filename = urlparse(url).path.strip('/')
    filename = re.sub(r'[^a-zA-Z0-9_-]', '_', filename)
    return filename[:100] + ".txt"

def is_valid_link(href, base_domain):
    """Kiểm tra xem link có hợp lệ để thêm vào hàng đợi không"""
    if not href:
        return False
    if href.startswith('#') or not (href.startswith('/') or href.startswith('http')):
        return False
    
    if href.startswith('http'):
        if urlparse(href).netloc != base_domain:
            return False 
            
    # Bỏ qua các trang "rác" của Wikipedia
    junk_prefixes = [
        '/wiki/Special:', '/wiki/T%E1%BA%ADp_tin:', '/wiki/File:', 
        '/wiki/Th%E1%BB%83_lo%E1%BA%A1i:', '/wiki/Category:',
        '/wiki/Wikipedia:', '/wiki/Help:', '/wiki/B%E1%BA%A3n_m%E1%BA%ABu:'
    ]
    if any(href.startswith(prefix) for prefix in junk_prefixes):
        return False
        
    return True

def scrape_and_save_article(soup, url):
    """Hàm bóc tách và lưu nội dung trang BÀI VIẾT (Không đổi)"""
    print(f"  -> [LOẠI TRANG: BÀI VIẾT]. Đang bóc tách...")
    
    content_div = soup.find('div', class_='mw-parser-output')
    if not content_div:
        print("  -> Lỗi: Không tìm thấy 'mw-parser-output'.")
        return

    # Dọn dẹp "rác"
    for junk in content_div.find_all(['table', 'div', 'span'], class_=['infobox', 'toc', 'mw-editsection', 'thumb']):
        if junk:
            junk.decompose()
            
    sections_to_remove = ['Tài liệu tham khảo', 'Chú thích', 'Xem thêm', 'Liên kết ngoài', 'Tham khảo']
    for h2 in content_div.find_all(['h2', 'h3']):
        h2_text = h2.get_text(strip=True).replace('[sửa | sửa mã nguồn]', '')
        if h2_text in sections_to_remove:
            for sibling in h2.find_next_siblings():
                sibling.decompose()
            h2.decompose()

    full_text = content_div.get_text()
    text = re.sub(r'\[\d+\]', '', full_text)
    text = re.sub(r'\[sửa \| sửa mã nguồn\]', '', text)
    cleaned_lines = [line.strip() for line in text.splitlines() if line.strip()]
    cleaned_data = '\n'.join(cleaned_lines)
    
    if len(cleaned_data) < 200:
        print(f"  -> Bỏ qua (nội dung quá ngắn).")
        return

    # Lưu file
    filename = clean_filename(url)
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(cleaned_data)
    print(f"  -> ĐÃ LƯU: {filepath}")

def find_and_queue_links(soup, base_url, current_depth): # <-- (ĐÃ THAY ĐỔI)
    """
    Hàm này tìm link và thêm vào hàng đợi VỚI ĐỘ SÂU MỚI.
    """
    links_found = 0
    main_content = soup.find('div', id='bodyContent') 
    if not main_content:
        main_content = soup 

    for link in main_content.find_all('a', href=True):
        href = link['href']
        
        if is_valid_link(href, DOMAIN_NAME):
            new_url = urljoin(base_url, href)
            
            if new_url not in visited and new_url not in (item[0] for item in queue):
                # Thêm vào hàng đợi với độ sâu + 1
                queue.append((new_url, current_depth + 1)) # <-- (ĐÃ THAY ĐỔI)
                links_found += 1
                
    print(f"  -> Đã tìm thấy {links_found} link mới (sẽ xử lý ở độ sâu {current_depth + 1}).")

# --- VÒNG LẶP CHÍNH CỦA SPIDER (ĐÃ THAY ĐỔI) ---
def run_spider():
    
    while queue:
        # 0. Kiểm tra giới hạn trang
        if len(visited) >= MAX_PAGES_TO_CRAWL:
            print(f"\n--- Đạt giới hạn {MAX_PAGES_TO_CRAWL} trang. Dừng lại. ---")
            break
            
        # 1. Lấy (url, depth) từ hàng đợi
        current_url, current_depth = queue.popleft() 

        # 2. Kiểm tra xem đã thăm chưa
        if current_url in visited:
            continue
            
        # 3. Đánh dấu là đã thăm
        visited.add(current_url)
        print(f"\n--- Đang xử lý trang {len(visited)}/{MAX_PAGES_TO_CRAWL} (Độ sâu: {current_depth}) ---")
        print(f"URL: {current_url}")

        # 4. === KIỂM TRA ĐỘ SÂU MỚI ===
        if current_depth > MAX_DEPTH:
            print("  -> Bỏ qua (Đã vượt quá độ sâu tối đa).")
            continue # Không xử lý trang này nữa

        # 5. Tải trang
        try:
            time.sleep(1) # Tôn trọng server
            response = requests.get(current_url, headers=HEADERS, timeout=10)
            response.raise_for_status()
            if 'text/html' not in response.headers.get('Content-Type', ''):
                print("  -> Bỏ qua (Không phải trang HTML)")
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            # 6. === LOGIC PHÂN LOẠI TRANG (Không đổi) ===
            
            # 6.1. Kiểm tra xem có phải BÀI VIẾT không?
            if soup.find('div', class_='mw-parser-output'):
                scrape_and_save_article(soup, current_url)
                # Đã lưu, giờ tìm link trong trang này
                find_and_queue_links(soup, current_url, current_depth)
                
            # 6.2. Kiểm tra xem có phải trang ĐỊNH HƯỚNG không?
            elif soup.find('div', id='disambig'):
                print("  -> [LOẠI TRANG: ĐỊNH HƯỚNG]. Chỉ tìm link.")
                find_and_queue_links(soup, current_url, current_depth)
                
            # 6.3. Kiểm tra xem có phải trang THỂ LOẠI không?
            elif soup.find('div', id='mw-pages'):
                print("  -> [LOẠI TRANG: THỂ LOẠI]. Chỉ tìm link.")
                find_and_queue_links(soup, current_url, current_depth)
                
            else:
                print("  -> Bỏ qua (Không nhận diện được loại trang)")

        except requests.exceptions.RequestException as e:
            print(f"  -> Lỗi khi tải {current_url}: {e}")
        except Exception as e:
            print(f"  -> Lỗi không xác định: {e}")

if __name__ == "__main__":
    run_spider()
    print(f"\n--- ĐÃ CRAWL XONG! ---")
    print(f"Tổng số trang đã xử lý: {len(visited)}")
    print(f"Dữ liệu đã được lưu tại: {OUTPUT_DIR}")