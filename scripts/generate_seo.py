"""Generate the static service and solution pages and their sitemap."""
from pathlib import Path
from html import escape as e
from urllib.parse import quote
import xml.etree.ElementTree as ET

from seo_common import BUSINESS_ID, ORIGIN, PHONE, metadata, structured
from seo_content import BUYING_GUIDES, PAGES
from blog_paths import BLOG_LAST_MODIFIED

ROOT = Path(__file__).resolve().parents[1]
BY_SLUG = {page.slug: page for page in PAGES}
GROUPS = {
    'servicos': (
        'Serviços', 'Serviços de gesso e drywall em São Paulo',
        'Instalação de paredes, forros, sancas e divisórias em São Paulo. Escolha o serviço e fale com a MC Gesso sobre sua obra.',
        'instalacao',
    ),
    'solucoes': (
        'Soluções', 'Soluções de gesso e drywall em São Paulo',
        'Encontre soluções para apartamentos, escritórios e lojas. Conheça opções de acabamento, iluminação e isolamento acústico para seu projeto.',
        'acabamento',
    ),
}
IMAGES = {
    'acabamento': 'Teto rebaixado com iluminação embutida em uma recepção',
    'instalacao': 'Instalação de forro em um ambiente comercial',
    'estrutura': 'Chapas e perfis separados para montagem de drywall',
    'planejamento': 'Equipe reunida para conferir plantas e amostras',
}
SEO_TITLES = {
    'divisoria-de-drywall-para-escritorio-em-sao-paulo': 'Divisória de drywall para escritório em SP',
    'parede-de-drywall-com-isolamento-acustico-em-sao-paulo': 'Parede de drywall acústica em São Paulo',
}


# Search-intent content by existing URL; no new landing pages.
SEARCH_INTENT = {
  "servicos/gesseiro-em-sao-paulo": [
    "Serviço de gesseiro: orçamento e contratação",
    "Para contratar um gesseiro em São Paulo, separe o serviço de teto, parede e acabamento. Em reformas de apartamentos, informe se há móveis, piso acabado ou restrições do condomínio. Em imóveis comerciais, indique a data de entrega e as áreas que precisam permanecer acessíveis.",
    "Como comparar o preço do gesseiro",
    "Forros costumam ser medidos em metros quadrados; sancas e cortineiros podem ser medidos em metros lineares. Peça que a proposta discrimine material, mão de obra, proteção do ambiente e acabamento contratado."
  ],
  "servicos/drywall-em-sao-paulo": [
    "Instalação de drywall: preço por m² e orçamento",
    "Para comparar o preço do drywall instalado, diferencie parede, divisória e forro. Uma parede com abertura de porta, reforço para mobiliário ou tratamento acústico requer uma composição diferente de uma parede simples. Informe comprimento, altura e quantidade de aberturas.",
    "Material e mão de obra",
    "Confira se o orçamento inclui perfis, chapas, fixações, tratamento de juntas e montagem. Pintura, elétrica e isolamento devem ter escopo explícito. Compare propostas pela mesma composição, não apenas pelo valor por metro quadrado."
  ],
  "servicos/forro-de-gesso-em-sao-paulo": [
    "Rebaixamento de teto e preço do forro de gesso por m²",
    "O orçamento de instalação de forro depende da área, altura de montagem, tipo de sistema e recortes. Um teto liso sem interferências é diferente de um projeto com sancas, cortineiros, iluminação embutida e acesso a equipamentos.",
    "Forro de gesso ou forro de drywall?",
    "A escolha depende das condições do teto e do acabamento desejado. Envie fotos do teto existente e indique o pé-direito, pontos de luz e dutos. Confirme na proposta o tratamento de juntas e a etapa em que a superfície será entregue."
  ],
  "servicos/sanca-de-gesso-em-sao-paulo": [
    "Sanca aberta, fechada ou invertida",
    "A sanca aberta pode acomodar iluminação indireta; a fechada cria um volume sem abertura aparente; a invertida pode produzir um efeito de luz junto à parede. A geometria precisa ser compatível com o pé-direito e o projeto elétrico.",
    "Preço da sanca de gesso com LED",
    "O comprimento em metros lineares, os cantos, o desenho e a integração com o forro alteram o orçamento. Informe se deseja fita LED, spots ou apenas a estrutura de gesso. Confirme separadamente o fornecimento e a instalação elétrica."
  ],
  "solucoes/forro-de-gesso-para-apartamento-em-sao-paulo": [
    "Forro de gesso para sala, quarto e cozinha",
    "Em apartamentos, o rebaixamento pode organizar iluminação, ocultar instalações e integrar cortineiros. Antes de definir alturas, confira vigas, tubulações, ar-condicionado e regras do condomínio. Em áreas sujeitas à umidade, o sistema deve ser especificado para as condições de uso.",
    "Orçamento por ambiente",
    "Envie medidas de cada cômodo e fotos do teto atual. Informe se a reforma será feita com o imóvel ocupado, se há marcenaria instalada e quais luminárias pretende utilizar. Esses dados ajudam a separar a montagem do acabamento e de serviços complementares."
  ],
  "solucoes/forro-de-gesso-tabicado-em-sao-paulo": [
    "Forro tabicado: acabamento e linha de sombra",
    "O forro tabicado cria um afastamento visual entre teto e parede. O detalhe exige alinhamento do perímetro, compatibilidade com os revestimentos verticais e planejamento dos encontros com portas, armários e cortineiros.",
    "Preço do forro tabicado instalado",
    "Além da metragem do teto, considere o comprimento do perímetro, os recortes e os encontros especiais. Envie planta ou desenho com as medidas para avaliar o acabamento desejado e comparar o orçamento com um forro liso convencional."
  ],
  "solucoes/cortineiro-de-gesso-com-led-em-sao-paulo": [
    "Cortineiro embutido com iluminação indireta",
    "O cortineiro precisa acomodar trilho, tecido e espaço de movimentação da cortina. Quando há LED, devem ser previstos o posicionamento da luz, a alimentação elétrica e o acesso para manutenção da fonte.",
    "Preço do cortineiro de gesso por metro",
    "Informe a largura da janela, o tipo de cortina, a profundidade disponível e se existe forro pronto. O orçamento deve distinguir o detalhe em gesso dos componentes de iluminação e do trabalho elétrico."
  ],
  "solucoes/divisoria-de-drywall-para-escritorio-em-sao-paulo": [
    "Divisórias corporativas para salas e escritórios",
    "A divisão de um escritório deve considerar circulação, portas, privacidade das reuniões e passagem de instalações. Para salas de atendimento e reunião, a configuração da parede e os encontros com teto e piso influenciam o desempenho acústico.",
    "Orçamento de divisória de drywall instalada",
    "Envie a planta do escritório, alturas, número de portas e necessidade de reforço para telas ou armários. Se a empresa estiver funcionando, informe horários disponíveis e áreas que precisam permanecer livres durante a obra."
  ],
  "solucoes/drywall-para-lojas-em-sao-paulo": [
    "Instalação de drywall para lojas, franquias e shopping centers",
    "Na implantação de uma unidade comercial, paredes e forros devem acompanhar o layout aprovado, a comunicação visual, a iluminação e o mobiliário. Informe o manual da franquia e as exigências do shopping antes de definir o escopo.",
    "Orçamento para implantação de ponto comercial",
    "Separe áreas de venda, estoque, provadores e ambientes técnicos no projeto. Informe a data prevista de inauguração e a sequência das demais equipes. A proposta deve indicar o que está incluído na montagem, no acabamento e nos reforços."
  ],
  "solucoes/parede-de-drywall-com-isolamento-acustico-em-sao-paulo": [
    "Drywall acústico: chapas, lã mineral e vedação",
    "O isolamento de uma parede de drywall depende da composição completa, incluindo número de chapas, perfis, preenchimento e vedação das juntas. Lã mineral pode fazer parte do sistema, mas não determina sozinha o desempenho final.",
    "Preço da parede de drywall com isolamento acústico",
    "Informe o tipo de ruído, o uso dos ambientes e as dimensões da parede. Portas, forros e passagens de instalações podem limitar o isolamento. Não compare propostas apenas pela espessura da parede: peça a composição e os requisitos de desempenho previstos."
  ],
  "servicos": [
    "Empresa de gesso e drywall: como pedir orçamento",
    "Se você procura instalação de gesso ou drywall em São Paulo, escolha primeiro a aplicação: teto, parede, divisória ou acabamento decorativo. Envie fotos, bairro e medidas para orientar a proposta.",
    "Preço instalado e escopo",
    "Forros e paredes geralmente são orçados por área; detalhes lineares podem ter outra unidade de medida. Confira material, mão de obra e acabamento para comparar serviços equivalentes."
  ],
  "solucoes": [
    "Soluções para reformas residenciais e obras comerciais",
    "O projeto define a solução: forros e iluminação em apartamentos, divisórias e privacidade em escritórios, paredes e acabamentos alinhados ao padrão de lojas e franquias.",
    "Planejamento de instalação",
    "Informe o uso do imóvel, a localização, as dimensões, as restrições de acesso e o prazo pretendido. A escolha do sistema deve considerar as instalações existentes e as necessidades de acabamento."
  ]
}


def intent_markup(path):
    heading, intro, subheading, detail = SEARCH_INTENT[path.strip('/')]
    return f'''<section class="buying-guide" aria-labelledby="contratacao">
  <h2 id="contratacao">{e(heading)}</h2>
  <p>{e(intro)}</p>
  <div class="topic"><h3>{e(subheading)}</h3><p>{e(detail)}</p></div>
</section>'''


def url(page):
    return f'/{page.group}/{page.slug}/'


def whatsapp(subject):
    service = subject[0].lower() + subject[1:]
    message = quote(
        f'Olá, MC Gesso! Gostaria de um orçamento para {service}.\n'
        'Bairro da obra: \nMedidas aproximadas, se houver: '
    )
    phone = ''.join(digit for digit in PHONE if digit.isdigit())
    return f'https://wa.me/{phone}?text={message}'


def cta(subject):
    return f'<a class="cta" href="{whatsapp(subject)}">Pedir orçamento no WhatsApp <span class="arrow" aria-hidden="true"></span></a>'


def cards(pages, with_lead=False):
    entries = []
    for page in pages:
        label = page.title.removesuffix(' em São Paulo')
        description = f'\n  <p>{e(page.lead)}</p>' if with_lead else ''
        entries.append(f'''<li class="card">
  <h3><a href="{url(page)}">{e(label)} <span class="arrow" aria-hidden="true"></span></a></h3>{description}
</li>''')
    return '<ul class="cards">\n' + '\n'.join(entries) + '\n</ul>'


def render(title, description, lead, path, image, content, crumbs, graph, seo_title=None):
    breadcrumbs = {
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': name, 'item': ORIGIN + link}
            for i, (name, link) in enumerate(crumbs, 1)
        ],
    }
    trail = ' <span aria-hidden="true">/</span> '.join(
        f'<a href="{link}">{e(name)}</a>' if i < len(crumbs) - 1 else f'<span aria-current="page">{e(name)}</span>'
        for i, (name, link) in enumerate(crumbs)
    )
    canonical = ORIGIN + path
    graph.append({'@type': 'WebPage', '@id': canonical + '#page', 'url': canonical,
                  'name': title, 'description': description, 'inLanguage': 'pt-BR',
                  'isPartOf': {'@id': ORIGIN + '/#website'},
                  'breadcrumb': {'@id': canonical + '#breadcrumb'},
                  'mainEntity': {'@id': graph[0]['@id']}})
    breadcrumbs['@id'] = canonical + '#breadcrumb'
    nav_links = []
    for group, (label, *_rest) in GROUPS.items():
        group_path = f'/{group}/'
        current = ' aria-current="page"' if path == group_path else ''
        nav_links.append(f'<a href="{group_path}"{current}>{label}</a>')
    nav = ''.join(nav_links)
    logo = '<img src="/assets/services/logo.webp" alt="" width="40" height="40" />'
    page = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
{metadata((seo_title or title) + ' | MC Gesso', description, path)}
<link rel="icon" type="image/svg+xml" sizes="any" href="/assets/brand/favicon.svg" />
<link rel="preload" href="/assets/services/montserrat-latin.woff2" as="font" type="font/woff2" crossorigin />
<link rel="stylesheet" href="/assets/css/services.css" />
{structured({'@context':'https://schema.org','@graph':[breadcrumbs]+graph})}
</head>
<body>
<a class="skip" href="#conteudo">Ir para o conteúdo</a>
<header class="site-header">
  <div class="wrap masthead">
    <a class="brand" href="/">{logo}<span>MC GESSO</span></a>
    <nav class="main-nav" aria-label="Menu principal">{nav}<a href="/blog/">Blog</a><a href="/#portfolio">Portfólio</a></nav>
    <a class="header-quote" href="{whatsapp(title)}">WhatsApp</a>
  </div>
</header>
<main id="conteudo" tabindex="-1">
  <div class="hero">
    <div class="wrap">
      <nav class="breadcrumb" aria-label="Caminho da página">{trail}</nav>
      <div class="hero-grid">
        <div>
          <h1>{e(title)}</h1>
          <p class="lead">{e(lead)}</p>
          <div class="hero-actions">
            {cta(title)}
            <a class="text-link" href="#orcamento">O que enviar para orçar</a>
          </div>
        </div>
        <figure class="hero-frame">
          <img class="cover" src="/assets/services/{image}.webp" width="800" height="500" alt="{e(IMAGES[image])}" fetchpriority="high" decoding="async" />
          <figcaption><a href="/#portfolio">Ver portfólio da MC Gesso <span class="arrow" aria-hidden="true"></span></a></figcaption>
        </figure>
      </div>
    </div>
  </div>
  <div class="wrap content">{content}</div>
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <a class="brand" href="/">{logo}<span>MC GESSO<span class="footer-city">São Paulo, SP</span></span></a>
    <nav aria-label="Links do rodapé"><a href="/servicos/">Serviços</a><a href="/solucoes/">Soluções</a><a href="tel:+5511986504178">(11) 98650-4178</a><a href="https://www.instagram.com/mc.gesso.ofc/">Instagram</a></nav>
  </div>
</footer>
</body>
</html>
'''
    target = ROOT / path.strip('/') / 'index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding='utf-8')


def quote_box(subject, details):
    items = ''.join(f'<li>{e(item)}</li>' for item in details)
    return f'''<aside class="quote-box" id="orcamento" aria-labelledby="titulo-orcamento">
  <h2 id="titulo-orcamento">O que enviar para orçamento</h2>
  <p>Envie o que já tiver. A equipe pode orientar quais informações faltam para avaliar a obra.</p>
  <ul>{items}</ul>
  {cta(subject)}
  <p class="quote-note">O WhatsApp abre com o serviço já preenchido.</p>
</aside>'''


def faq_block(items, subject):
    questions = '\n'.join(
        f'<details{" open" if index == 0 else ""}><summary>{e(q)}</summary><p>{e(answer)}</p></details>'
        for index, (q, answer) in enumerate(items)
    )
    return f'''<section class="faq" aria-labelledby="perguntas">
  <h2 id="perguntas">Dúvidas antes de contratar</h2>
  {questions}
  <div class="faq-contact">
    <p>Quer saber se a solução cabe na sua obra? Envie uma foto ou a planta para a equipe avaliar.</p>
    {cta(subject)}
  </div>
</section>'''


def faq_schema(items):
    return {
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': answer}}
            for q, answer in items
        ],
    }


def topics_markup(points):
    return '\n'.join(f'<div class="topic"><h3>{e(heading)}</h3><p>{e(body)}</p></div>'
                     for heading, body in points)


for page in PAGES:
    path = url(page)
    service = {
        '@type': 'Service', '@id': ORIGIN + path + '#service', 'name': page.title,
        'serviceType': page.title.removesuffix(' em São Paulo'),
        'description': page.description, 'url': ORIGIN + path,
        'provider': {'@id': BUSINESS_ID}, 'areaServed': {'@type': 'City', 'name': 'São Paulo'},
    }
    guide = BUYING_GUIDES[page.slug]
    questions = guide.faq + page.faq
    body = f'''
<div class="service-grid">
  <div>
    <section aria-labelledby="escopo">
      <h2 id="escopo">O que considerar no projeto</h2>
      {topics_markup(page.sections)}
    </section>
    <section class="buying-guide" aria-labelledby="guia">
      <h2 id="guia">{e(guide.heading)}</h2>
      <p>{e(guide.intro)}</p>
      {topics_markup(guide.points)}
    </section>
  </div>
  {quote_box(page.title, page.quote_details)}
</div>
{intent_markup(path)}
{faq_block(questions, page.title)}
<section class="related" aria-labelledby="relacionados">
  <h2 id="relacionados">Veja também para esta obra</h2>
  {cards([BY_SLUG[slug] for slug in page.related])}
</section>'''
    render(page.title, page.description, page.lead, path, page.image, body,
           [('Início', '/'), (GROUPS[page.group][0], f'/{page.group}/'), (page.title, path)],
           [service, faq_schema(questions)], SEO_TITLES.get(page.slug))


GROUP_GUIDES = {
    'servicos': (
        ('Quando contratar um gesseiro?', 'Forros, sancas e acabamento em gesso entram no trabalho do gesseiro. Para construir paredes ou divisórias, descreva como o ambiente será usado para avaliar o sistema em drywall.'),
        ('Como comparar propostas?', 'Confira se metragem, materiais, altura, recortes, preparo do local e etapa de entrega estão descritos. Um valor menor pode corresponder a um escopo diferente.'),
    ),
    'solucoes': (
        ('Apartamento, escritório ou loja?', 'Em apartamentos, poucas medidas e fotos já ajudam a discutir altura e iluminação. Em escritórios, inclua circulação e privacidade. Em lojas, envie layout, padrão da rede e data prevista de abertura.'),
        ('Quando vale enviar uma planta?', 'A planta ajuda a localizar paredes, portas e mudanças de altura. Se ela estiver desatualizada, acrescente fotos recentes e indique o que precisa continuar em uso durante a instalação.'),
    ),
}
GROUP_FAQ = {
    'servicos': (
        ('Posso pedir orçamento sem a metragem exata?', 'Sim. Envie fotos e medidas aproximadas. A equipe pode indicar se será necessário confirmar dimensões antes de elaborar a proposta.'),
        ('Qual a diferença entre forro de gesso e drywall?', 'Forro descreve a aplicação no teto. Drywall é um sistema que pode ser usado em forros, paredes ou divisórias. A estrutura se define conforme o ambiente.'),
        ('O preço por m² inclui o acabamento?', 'A proposta precisa descrever a etapa de entrega e os serviços incluídos. Informe se você precisa de recortes, preparo de superfície ou outros acabamentos.'),
    ),
    'solucoes': (
        ('Qual solução devo escolher se ainda estou planejando?', 'Diga se a obra é em apartamento, escritório ou loja e qual problema precisa resolver. Medidas aproximadas e fotos permitem começar a conversa.'),
        ('A MC Gesso atende obras de lojas e franquias?', 'Sim. Envie o endereço, a planta ou o manual da rede, e informe a data prevista de abertura para avaliar o escopo.'),
        ('Preciso de um projeto completo para pedir orçamento?', 'Você pode iniciar com fotos e medidas. Se houver instalações, marcenaria ou regras do imóvel a considerar, envie esses detalhes quando estiverem disponíveis.'),
    ),
}

for group, (label, title, description, image) in GROUPS.items():
    path = f'/{group}/'
    pages = [p for p in PAGES if p.group == group]
    other = 'solucoes' if group == 'servicos' else 'servicos'
    heading = 'Escolha o serviço' if group == 'servicos' else 'Escolha o tipo de projeto'
    other_label = 'Ver soluções por tipo de projeto' if group == 'servicos' else 'Ver todos os serviços'
    body = f'''
<section class="directory" aria-labelledby="opcoes">
  <div class="section-heading"><h2 id="opcoes">{heading}</h2><a href="/{other}/">{other_label} <span class="arrow" aria-hidden="true"></span></a></div>
  {cards(pages, with_lead=True)}
</section>
<div class="service-grid directory-guide">
  <section aria-labelledby="guia">
    <h2 id="guia">Como definir o escopo da sua obra</h2>
    {topics_markup(GROUP_GUIDES[group])}
  </section>
  {quote_box(title, ('Bairro e tipo de obra', 'Fotos e medidas aproximadas', 'Prazo desejado ou planta, se houver'))}
</div>
{intent_markup(path)}
{faq_block(GROUP_FAQ[group], title)}'''
    collection = {
        '@type': 'ItemList', '@id': ORIGIN + path + '#itens', 'name': title,
        'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'url': ORIGIN + url(p), 'name': p.title}
            for i, p in enumerate(pages, 1)
        ],
    }
    render(title, description, description, path, image, body, [('Início', '/'), (label, path)], [collection, faq_schema(GROUP_FAQ[group])])

# Dates of the last significant published update for each URL.
LAST_MODIFIED = {
    '/': '2026-11-30',
    '/servicos/': '2026-12-03',
    '/solucoes/': '2026-12-03',
    '/servicos/gesseiro-em-sao-paulo/': '2026-12-03',
    '/servicos/drywall-em-sao-paulo/': '2026-12-03',
    '/servicos/forro-de-gesso-em-sao-paulo/': '2026-12-03',
    '/servicos/sanca-de-gesso-em-sao-paulo/': '2026-12-03',
    '/solucoes/forro-de-gesso-para-apartamento-em-sao-paulo/': '2026-12-03',
    '/solucoes/forro-de-gesso-tabicado-em-sao-paulo/': '2026-12-03',
    '/solucoes/cortineiro-de-gesso-com-led-em-sao-paulo/': '2026-12-03',
    '/solucoes/divisoria-de-drywall-para-escritorio-em-sao-paulo/': '2026-12-03',
    '/solucoes/drywall-para-lojas-em-sao-paulo/': '2026-12-03',
    '/solucoes/parede-de-drywall-com-isolamento-acustico-em-sao-paulo/': '2026-12-03',
}

LAST_MODIFIED.update(BLOG_LAST_MODIFIED)

ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('', ns)
root = ET.Element('{' + ns + '}urlset')
for path in ['/', '/servicos/', '/solucoes/'] + [url(page) for page in PAGES] + list(BLOG_LAST_MODIFIED):
    item = ET.SubElement(root, '{' + ns + '}url')
    ET.SubElement(item, '{' + ns + '}loc').text = ORIGIN + path
    if path in LAST_MODIFIED:
        ET.SubElement(item, '{' + ns + '}lastmod').text = LAST_MODIFIED[path]
ET.indent(root)
ET.ElementTree(root).write(ROOT / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
print(f'Generated {len(PAGES)} landing pages, 2 hubs and sitemap ({13 + len(BLOG_LAST_MODIFIED)} URLs).')
