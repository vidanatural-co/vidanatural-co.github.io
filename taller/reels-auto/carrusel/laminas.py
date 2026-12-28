from playwright.sync_api import sync_playwright as P
from PIL import Image
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1350});g.goto('file:///home/claude/car/i.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(500)
    s=g.locator('.s')
    for i in range(6): s.nth(i).screenshot(path=f'Probioticos lamina {i+1}.jpg',type='jpeg',quality=93)
o=Image.new('RGB',(1640,1366),'#888')
for i in range(6): o.paste(Image.open(f'Probioticos lamina {i+1}.jpg').resize((540,675)),((i%3)*550,(i//3)*691))
o.save('hoja.jpg')
