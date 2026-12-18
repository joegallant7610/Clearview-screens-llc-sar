import tempfile,runpy,os,shutil
from pathlib import Path
render=runpy.run_path('.github/scripts/guides.py')['render']
with tempfile.TemporaryDirectory() as tmp:
    for f in ['index.html','lanai-screen-repair.html','sitemap.xml']:shutil.copy(f,tmp)
    os.chdir(tmp)
    item=dict(day='2026-01-01',title='Lanai Screen Repair vs Replacement: Choosing a Panel',service='/lanai-screen-repair.html',description='Compare the condition of your screen panels before choosing a repair or a replacement.',sections=[{'heading':t,'text':'Review the condition of the panel. '*13} for t in ['Where to look','What to ask','Request an estimate']])
    render([item])
    p=Path('guides/2026-01-01.html')
    before=p.read_text()
    item['refresh']=True
    p.write_text(before+'<!--manual edit-->')
    render([item])
    assert 'manual edit' in p.read_text()
    p.write_text(before)
    render([item])
    after=p.read_text()
    assert 'data-optimized' in after and 'ClearView</title>' in after
    assert '<h1>'+item['title']+'</h1>' in after
    render([item])
    assert p.read_text()==after
    assert Path('sitemap.xml').read_text().count(p.name)==1
    print('Guide refresh, preservation and idempotence passed')
