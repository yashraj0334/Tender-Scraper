from playwright.sync_api import sync_playwright
import time

def get_text_from_label(page, label_text):
    """
    Yeh function label text (jaise 'Tender ID') ko dhundhta hai
    aur uske bagal wale cell (td) se value nikalta hai.
    """
    try:
        # XPath logic: Wo 'td' dhundho jisme label likha ho, fir uska agla 'td' pakdo
        xpath = f"//td[contains(., '{label_text}')]/following-sibling::td[1]"
        
        if page.locator(xpath).first.count() > 0:
            text = page.locator(xpath).first.inner_text()
            return text.strip()
        return "N/A"
    except:
        return "N/A"

def perform_search(page, keyword):
    """
    Search box dhund kar keyword type karta hai aur Go dabata hai.
    """
    if page.locator("#Go").count() > 0:
        try:
            page.fill("#sch_box", keyword)
        except:
            # Fallback agar main ID na mile
            page.locator("#TenderSearch input[type='text']").first.fill(keyword)
        
        page.click("#Go")
        # Results table ka wait karein
        page.wait_for_selector("#table", state="visible", timeout=30000)
    else:
        raise Exception("Search button not found on home page.")

def run_scraper(keyword):
    url = "https://mahatenders.gov.in/nicgep/app"
    final_data = []

    print(f"--- Starting Final Scraper for: {keyword} ---")

    try:
        with sync_playwright() as p:
            # Browser visible mode mein open hoga
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(viewport={'width': 1366, 'height': 768})
            page = context.new_page()
            
            print("1. Navigating to site...")
            page.goto(url, timeout=60000)
            
            print("2. Performing Search...")
            perform_search(page, keyword)
            
            # Count total tenders
            links_selector = "#table tbody tr td:nth-child(5) a"
            total_count = page.locator(links_selector).count()
            print(f"   Found {total_count} tenders. Starting extraction...")

            for i in range(total_count):
                # S.No generate karein (1, 2, 3...)
                s_no = i + 1
                print(f"   Processing Tender {s_no}/{total_count}...")
                
                # Agar table gayab ho jaye to wapas search karein
                if page.locator(links_selector).count() == 0:
                    print("      Table lost. Re-searching...")
                    page.goto(url)
                    perform_search(page, keyword)

                # Link dhoondh kar click karein
                link = page.locator(links_selector).nth(i)
                
                try:
                    with page.expect_navigation():
                        link.click()
                except Exception as e:
                    print(f"      Click failed. Retrying...")
                    page.goto(url)
                    perform_search(page, keyword)
                    page.locator(links_selector).nth(i).click()

                # Detail page load hone ka wait karein
                try:
                    page.wait_for_selector("text=Organisation Chain", timeout=30000)
                except:
                    print("      Detail page not loaded. Skipping...")
                    page.go_back() 
                    continue

                # --- DATA EXTRACTION (Using your paths) ---
                
                # 1. Tender ID & Org Chain
                tender_id = get_text_from_label(page, "Tender ID")
                org_chain = get_text_from_label(page, "Organisation Chain")
                
                # 2. Title & Work Description (Jo aapne path diye the)
                title = get_text_from_label(page, "Title") 
                work_desc = get_text_from_label(page, "Work Description")
                
                # 3. Values (Aapke snippet ke hisab se exact text)
                tender_value = get_text_from_label(page, "Tender Value in")
                emd_amount = get_text_from_label(page, "EMD Amount in")
                
                # 4. Date
                bid_end_date = get_text_from_label(page, "Bid Submission End Date")

                # Data list taiyar karein
                row_data = [
                    s_no,            # Col 1: S.No
                    tender_id,       # Col 2: Tender ID
                    org_chain,       # Col 3: Organisation Chain
                    title,           # Col 4: Title
                    work_desc,       # Col 5: Work Description
                    tender_value,    # Col 6: Tender Value
                    emd_amount,      # Col 7: EMD Amount
                    bid_end_date     # Col 8: Date
                ]
                
                final_data.append(row_data)
                print(f"      Scraped S.No {s_no}: {tender_id}")

                # --- GO BACK (Using Website Button) ---
                print("      Clicking 'Back' Button...")
                
                # Aapke diye hue HTML path ke hisab se 'Back' button dhundhna
                back_button = page.locator("a[title='Back']")
                
                if back_button.count() > 0:
                    back_button.click()
                    try:
                        # Table wapas aane ka wait karein
                        page.wait_for_selector("#table", state="visible", timeout=30000)
                    except:
                        print("      Back button failed. Re-searching...")
                        page.goto(url)
                        perform_search(page, keyword)
                else:
                    # Agar button na mile to force reload
                    print("      Back button not found. Reloading...")
                    page.goto(url)
                    perform_search(page, keyword)
                
            browser.close()

    except Exception as e:
        print(f"Error: {e}")
        return final_data

    return final_data