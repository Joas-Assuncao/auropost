export function PostCardIG() {
  return (
    <div className="orb-card orb-post" aria-hidden="true">
      <div className="orb-post-head">
        <div className="orb-avatar" style={{ backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)" }}>L</div>
        <div className="orb-post-meta">
          <div className="orb-post-handle">estudiolume</div>
          <div className="orb-post-loc">São Paulo · BR</div>
        </div>
        <span className="orb-post-more">···</span>
      </div>
      <div className="orb-post-img">
        <svg viewBox="0 0 120 120" width="100%" height="100%" preserveAspectRatio="none">
          <defs>
            <pattern id="orb-post-stripes" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <line x1="0" y1="0" x2="0" y2="6" stroke="#E5E7EB" strokeWidth="3" />
            </pattern>
          </defs>
          <rect width="120" height="120" fill="#F9FAFB" />
          <rect width="120" height="120" fill="url(#orb-post-stripes)" />
        </svg>
        <span className="orb-tag" style={{ padding: "5px 7px 4px", backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)", borderColor: "rgb(0, 44, 243)" }}>FEED</span>
      </div>
      <div className="orb-post-icons">
        <span style={{ color: "rgb(0, 44, 243)" }}>♥</span>
        <span>💬</span>
        <span>↗</span>
        <span className="orb-post-time">há 4 min</span>
      </div>
    </div>
  )
}

export function CarrosselCardLI() {
  return (
    <div className="orb-card orb-carr" aria-hidden="true">
      <div className="orb-carr-stack">
        <div className="orb-carr-slide orb-carr-s3" />
        <div className="orb-carr-slide orb-carr-s2" />
        <div className="orb-carr-slide orb-carr-s1">
          <span className="orb-mono">SLIDE 1/5</span>
          <div className="orb-carr-title">Cadência editorial sem ferramenta.</div>
          <div className="orb-carr-byline">@norte.plus</div>
        </div>
      </div>
      <div className="orb-carr-dots">
        <span className="is-on" style={{ color: "rgb(0, 44, 243)", backgroundColor: "rgb(0, 44, 243)" }} />
        <span /><span /><span /><span />
      </div>
      <span className="orb-tag orb-tag-floating" style={{ padding: "5px 7px 4px", backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)", borderColor: "rgb(0, 44, 243)" }}>CARROSSEL</span>
    </div>
  )
}

export function EmailCard() {
  return (
    <div className="orb-card orb-email" aria-hidden="true">
      <div className="orb-email-row">
        <span className="orb-email-k">para</span>
        <span className="orb-email-v">18.420 assinantes</span>
      </div>
      <div className="orb-email-row">
        <span className="orb-email-k">de</span>
        <span className="orb-email-v">norte+</span>
      </div>
      <div className="orb-email-subject">Quando parar de operar a ferramenta.</div>
      <div className="orb-email-body">
        <span /><span /><span style={{ width: "76%" }} />
      </div>
      <div className="orb-email-foot">
        <span className="orb-email-dot" style={{ color: "rgb(0, 44, 243)", backgroundColor: "rgb(0, 44, 243)" }} />
        <span className="orb-mono">ENVIANDO · 64% ABERTURA</span>
      </div>
      <span className="orb-tag orb-tag-corner" style={{ backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)", borderColor: "rgb(0, 44, 243)" }}>E-MAIL</span>
    </div>
  )
}

export function ArticleCard() {
  return (
    <div className="orb-card orb-art" aria-hidden="true">
      <div className="orb-art-hero">
        <svg viewBox="0 0 160 60" width="100%" height="100%" preserveAspectRatio="none">
          <defs>
            <pattern id="orb-art-stripes" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <line x1="0" y1="0" x2="0" y2="8" stroke="#E5E7EB" strokeWidth="4" />
            </pattern>
          </defs>
          <rect width="160" height="60" fill="#F9FAFB" />
          <rect width="160" height="60" fill="url(#orb-art-stripes)" />
        </svg>
      </div>
      <div className="orb-art-byline">
        <span className="orb-mono">ARTIGO · BLOG</span>
        <span>7 min</span>
      </div>
      <div className="orb-art-title">
        Por que sua marca precisa <em>parar de operar a ferramenta</em>.
      </div>
      <div className="orb-art-author">
        <span className="orb-avatar-sm" style={{ backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)" }}>L</span>
        Lia Sant&apos;Anna
      </div>
    </div>
  )
}

export function HeroFeed() {
  return (
    <div className="hero-feed" aria-hidden="true">
      <div className="hero-feed-row" style={{ gap: "14px" }}>
        <span className="hero-feed-pic" data-kind="post">
          <svg viewBox="0 0 20 20" width="20" height="20">
            <rect width="20" height="20" rx="4" fill="#F3F4F6" stroke="#E5E7EB" strokeWidth="0.6" />
            <rect x="3.5" y="4.5" width="13" height="8" rx="1.2" fill="none" stroke="#9CA3AF" strokeWidth="0.9" />
            <circle cx="6" cy="16" r="1" fill="#9CA3AF" />
            <circle cx="10" cy="16" r="1" fill="#9CA3AF" />
            <circle cx="14" cy="16" r="1" fill="#9CA3AF" />
          </svg>
        </span>
        <div className="hero-feed-body">
          <div className="hero-feed-line" style={{ fontSize: "11px" }}><b>Post · Instagram</b> publicado há 4 min</div>
          <div className="hero-feed-sub">@estudiolume · revisado por Lia</div>
        </div>
        <span className="hero-feed-status is-ok" style={{ borderColor: "rgb(0, 44, 243)", color: "rgb(0, 44, 243)", backgroundColor: "rgb(221, 227, 254)", padding: "6px 9px 4px" }}>publicado</span>
      </div>

      <div className="hero-feed-row hero-feed-row-active" style={{ gap: "14px" }}>
        <span className="hero-feed-pic" data-kind="email">
          <svg viewBox="0 0 20 20" width="20" height="20">
            <rect width="20" height="20" rx="4" fill="#F3F4F6" stroke="#E5E7EB" strokeWidth="0.6" />
            <rect x="3" y="6" width="14" height="10" rx="1.4" fill="none" stroke="#6B7280" strokeWidth="1" />
            <path d="M3.5 7 L10 12 L16.5 7" stroke="#6B7280" strokeWidth="1" fill="none" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </span>
        <div className="hero-feed-body">
          <div className="hero-feed-line" style={{ fontSize: "12px" }}><b>Newsletter · Norte+</b> 12.482 / 18.420 enviados</div>
          <div className="hero-feed-sub">abertura 64% · cresce a cada segundo</div>
        </div>
        <span className="hero-feed-status is-live" style={{ borderColor: "rgb(0, 44, 243)", color: "rgb(0, 44, 243)", padding: "6px 9px 5px" }}>
          <span className="hero-feed-dot" style={{ backgroundColor: "rgb(0, 44, 243)" }} /> ao vivo
        </span>
      </div>

      <div className="hero-feed-row" style={{ gap: "14px" }}>
        <span className="hero-feed-pic" data-kind="article">
          <svg viewBox="0 0 20 20" width="20" height="20">
            <rect width="20" height="20" rx="4" fill="#F3F4F6" stroke="#E5E7EB" strokeWidth="0.6" />
            <line x1="5" y1="6.5" x2="15" y2="6.5" stroke="#6B7280" strokeWidth="1.1" strokeLinecap="round" />
            <line x1="5" y1="10" x2="15" y2="10" stroke="#9CA3AF" strokeWidth="1.1" strokeLinecap="round" />
            <line x1="5" y1="13.5" x2="12" y2="13.5" stroke="#9CA3AF" strokeWidth="1.1" strokeLinecap="round" />
          </svg>
        </span>
        <div className="hero-feed-body">
          <div className="hero-feed-line" style={{ fontSize: "11px" }}><b>Artigo · Grão</b> 78% leem até o fim</div>
          <div className="hero-feed-sub">3 derivados saíram automaticamente</div>
        </div>
        <span className="hero-feed-status is-ok" style={{ borderColor: "rgb(0, 44, 243)", color: "rgb(0, 44, 243)", backgroundColor: "rgb(221, 227, 254)", padding: "6px 9px 5px" }}>on-time</span>
      </div>
    </div>
  )
}

export function TileSocial() {
  return (
    <div className="tile-card tile-social" aria-hidden="true">
      <div className="tile-cal">
        <div className="tile-cal-head">
          <span className="orb-mono">SEM 22 · CALENDÁRIO</span>
          <span className="tile-cal-dots"><span /><span /><span /></span>
        </div>
        <div className="tile-cal-grid">
          {["seg", "ter", "qua", "qui", "sex", "sáb", "dom"].map((d, i) => (
            <div key={d} className={`tile-cal-cell${[0, 2, 3, 5].includes(i) ? " has" : ""}${i === 3 ? " is-active" : ""}`}>
              <div className="tile-cal-d">{d}</div>
              <div className="tile-cal-dot" />
            </div>
          ))}
        </div>
      </div>
      <div className="tile-post">
        <div className="tile-post-head">
          <span className="tile-avatar">L</span>
          <span className="tile-post-handle">estudiolume</span>
          <span className="tile-post-more">···</span>
        </div>
        <div className="tile-post-img">
          <svg viewBox="0 0 120 120" width="100%" height="100%" preserveAspectRatio="none">
            <defs>
              <pattern id="tile-stripes" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                <line x1="0" y1="0" x2="0" y2="6" stroke="#E5E7EB" strokeWidth="3" />
              </pattern>
            </defs>
            <rect width="120" height="120" fill="#F9FAFB" />
            <rect width="120" height="120" fill="url(#tile-stripes)" />
          </svg>
          <span className="tile-chip">POST · IG</span>
        </div>
        <div className="tile-post-foot">
          <span>♥ 2.412</span>
          <span>💬 184</span>
          <span className="tile-post-time">há 4 min</span>
        </div>
      </div>
      <div className="tile-status">
        <span className="tile-status-dot" />
        <span className="orb-mono">PUBLICANDO EM 3 CANAIS</span>
      </div>
    </div>
  )
}

export function TileEmail() {
  return (
    <div className="tile-card tile-email" aria-hidden="true">
      <div className="tile-email-head">
        <span className="orb-mono">CAMPANHA E-1709</span>
        <span className="tile-email-status">ENVIANDO</span>
      </div>
      <div className="tile-email-rows">
        <div className="tile-email-row">
          <span className="tile-email-k">para</span>
          <span className="tile-email-v">18.420 assinantes</span>
        </div>
        <div className="tile-email-row">
          <span className="tile-email-k">de</span>
          <span className="tile-email-v">norte+</span>
        </div>
      </div>
      <div className="tile-email-subject">Quando parar de operar a ferramenta.</div>
      <div className="tile-email-body">
        <span /><span style={{ width: "80%" }} /><span style={{ width: "62%" }} />
      </div>
      <div className="tile-email-progress">
        <div className="tile-email-progress-track">
          <div className="tile-email-progress-fill" style={{ width: "68%" }} />
        </div>
        <span className="orb-mono">68% · 64% ABERTURA</span>
      </div>
    </div>
  )
}

export function TileContent() {
  return (
    <div className="tile-card tile-content" aria-hidden="true">
      <div className="tile-content-hero">
        <svg viewBox="0 0 160 60" width="100%" height="100%" preserveAspectRatio="none">
          <defs>
            <pattern id="tile-art-stripes" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <line x1="0" y1="0" x2="0" y2="8" stroke="#E5E7EB" strokeWidth="4" />
            </pattern>
          </defs>
          <rect width="160" height="60" fill="#F9FAFB" />
          <rect width="160" height="60" fill="url(#tile-art-stripes)" />
        </svg>
        <span className="tile-chip">ARTIGO · BLOG</span>
      </div>
      <div className="tile-content-byline">
        <span className="orb-mono">7 MIN · GRÃO</span>
        <span>há 2d</span>
      </div>
      <h5 className="tile-content-title">
        Por que sua marca precisa <em>parar de operar a ferramenta</em>.
      </h5>
      <div className="tile-content-meta">
        <span className="tile-avatar tile-avatar-sm">L</span>
        <span>Lia Sant&apos;Anna</span>
        <span className="tile-content-score">SCORE 92</span>
      </div>
    </div>
  )
}

export function TileAnalytics() {
  const pts: [number, number][] = [
    [0, 56], [22, 50], [44, 52], [66, 40], [88, 36], [110, 30], [132, 24], [154, 16], [176, 12], [200, 8],
  ]
  const linePath = pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p[0]} ${p[1]}`).join(" ")
  const areaPath = `${linePath} L 200 70 L 0 70 Z`
  return (
    <div className="tile-card tile-analytics" aria-hidden="true">
      <div className="tile-an-head">
        <div className="tile-an-head-l">
          <span className="orb-mono">ENTREGA · MAI/26</span>
          <span className="tile-an-num" style={{ justifyContent: "flex-start", alignItems: "center" }}>
            2.840<em style={{ color: "rgb(0, 44, 243)", borderColor: "rgb(0, 44, 243)", opacity: "1", backgroundColor: "rgba(0, 44, 243, 0.106)" } as React.CSSProperties}>+18%</em>
          </span>
        </div>
        <div className="tile-an-segs">
          <span className="is-on">SEMANA</span>
          <span>MÊS</span>
          <span>ANO</span>
        </div>
      </div>
      <div className="tile-an-chart">
        <svg viewBox="0 0 200 70" preserveAspectRatio="none" width="100%" height="100%">
          <defs>
            <linearGradient id="tile-an-grad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#9CA3AF" stopOpacity="0.18" />
              <stop offset="1" stopColor="#9CA3AF" stopOpacity="0" />
            </linearGradient>
          </defs>
          {[14, 28, 42, 56].map((y) => (
            <line key={y} x1="0" y1={y} x2="200" y2={y} stroke="#F3F4F6" strokeWidth="0.8" />
          ))}
          <path d={areaPath} fill="url(#tile-an-grad)" />
          <path d={linePath} fill="none" stroke="#6B7280" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
          <circle cx="176" cy="12" r="2.4" fill="#fff" stroke="#6B7280" strokeWidth="1.2" />
          <line x1="176" y1="0" x2="176" y2="70" stroke="#E5E7EB" strokeWidth="0.8" strokeDasharray="2 3" />
        </svg>
      </div>
      <div className="tile-an-stats">
        <div className="tile-an-stat"><span className="orb-mono">POSTS</span><span className="tile-an-v">412</span></div>
        <div className="tile-an-stat"><span className="orb-mono">E-MAILS</span><span className="tile-an-v">38</span></div>
        <div className="tile-an-stat"><span className="orb-mono">ARTIGOS</span><span className="tile-an-v">12</span></div>
        <div className="tile-an-stat"><span className="orb-mono">SCORE</span><span className="tile-an-v">92</span></div>
      </div>
    </div>
  )
}

export function TileBrandDNA() {
  return (
    <div className="tile-card tile-brand" aria-hidden="true">
      <div className="tile-brand-head">
        <span className="orb-mono">BRAND DNA</span>
        <span className="tile-brand-pill" style={{ textAlign: "center", backgroundColor: "rgb(0, 44, 243)", margin: "3px 0px 0px", height: "22px", padding: "5px 7px 4px" }}>VERSIONADO</span>
      </div>
      <div className="tile-brand-grid">
        <div className="tile-brand-cell tile-brand-logo">
          <span className="orb-mono">LOGO</span>
          <div className="tile-brand-logo-mark">
            <svg viewBox="0 0 826 191" height="20" aria-label="auropost" style={{ display: "block", color: "#374151", height: "20px", width: "auto" }} xmlns="http://www.w3.org/2000/svg">
              <g fill="currentColor">
                <path d="M802.456 0C802.888 0.060376 802.598 -0.0150769 803.199 0.511437C803.359 14.1071 802.919 28.2391 803.453 41.7726C810.843 41.6439 818.514 41.7473 825.926 41.746C826.024 50.5498 826.024 59.3545 825.931 68.1587L803.408 68.0886C802.839 80.764 803.493 93.8354 803.172 106.44C802.701 125.081 810.554 123.55 825.935 123.092C826.002 131.86 826.015 140.628 825.975 149.396L821.397 149.454C818.367 149.52 815.337 149.52 812.307 149.449C794.185 148.979 777.38 143.536 774.955 122.6C773.429 109.406 774.083 94.5097 774.203 81.1195C774.394 60.2708 773.629 38.9998 774.301 18.206L802.456 0Z" />
                <path d="M52.2697 40.191C71.7278 39.4993 94.1873 40.1581 113.875 40.2074C105 54.4721 82.3771 60.8644 66.644 63.7421C55.847 65.5751 45.5059 65.0597 36.8935 72.9645C17.7722 90.5157 29.036 122.062 55.1422 123.229C62.9066 123.629 70.5127 120.938 76.2905 115.744C85.3831 107.434 85.553 98.2926 85.8418 86.7795C86.3317 67.2612 97.8402 65.2861 113.863 66.3875C114.159 92.9045 114.219 121.471 113.804 147.912L85.7666 147.939L85.7328 138.208C78.0346 144.605 72.3507 147.855 62.1578 149.124C47.7867 150.918 32.0513 146.607 20.6313 137.764C9.29012 128.885 2.00754 115.824 0.424801 101.529C-3.44563 68.0234 19.552 43.5911 52.2697 40.191Z" />
              </g>
            </svg>
          </div>
        </div>
        <div className="tile-brand-cell tile-brand-palette">
          <span className="orb-mono">PALETA</span>
          <div className="tile-brand-swatches">
            <span style={{ background: "rgb(0, 44, 243)" }} />
            <span style={{ background: "rgb(80, 108, 235)" }} />
            <span style={{ background: "rgb(128, 148, 240)" }} />
            <span style={{ border: "1px solid #E5E7EB", background: "rgb(221, 227, 254)" }} />
          </div>
        </div>
        <div className="tile-brand-cell tile-brand-type">
          <span className="orb-mono">TIPOGRAFIA</span>
          <div className="tile-brand-type-sample">
            <span className="tile-brand-type-display">Aa</span>
            <div className="tile-brand-type-info">
              <div className="tile-brand-type-name">Inter</div>
              <div className="tile-brand-type-italic">italic · regular</div>
            </div>
          </div>
        </div>
        <div className="tile-brand-cell tile-brand-voice">
          <span className="orb-mono">VOZ</span>
          <div className="tile-brand-chips">
            <span style={{ backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)", padding: "5px 8px 4px" }}>direta</span>
            <span style={{ backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)" }}>editorial</span>
            <span style={{ backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)" }}>hype</span>
            <span style={{ backgroundColor: "rgb(221, 227, 254)", color: "rgb(0, 44, 243)", padding: "5px 8px 4px" }}>1ª pessoa</span>
          </div>
        </div>
      </div>
      <div className="tile-brand-foot" style={{ alignItems: "baseline" }}>
        <span className="tile-status-dot" style={{ backgroundColor: "rgb(0, 44, 243)" }} />
        <span className="orb-mono">APLICADO EM TODA ENTREGA</span>
      </div>
    </div>
  )
}

export function TileFaq() {
  const items = [
    { q: "Como funciona a cobrança?", a: "Por peça finalizada." },
    { q: "Tem assento mínimo?", a: "Não — volume flexível mês a mês." },
    { q: "Vocês entregam pronto para publicar?", a: "" },
    { q: "Qual o prazo de retorno?", a: "" },
  ]
  return (
    <div className="tile-card tile-faq" aria-hidden="true">
      <div className="tile-faq-head">
        <span className="orb-mono">CENTRAL DE DÚVIDAS</span>
        <span className="tile-faq-counter">04 / 12</span>
      </div>
      <div className="tile-faq-search">
        <svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="#9CA3AF" strokeWidth="1.4" strokeLinecap="round">
          <circle cx="6" cy="6" r="4.2" />
          <line x1="9.4" y1="9.4" x2="12.5" y2="12.5" />
        </svg>
        <span className="tile-faq-search-text">como funciona a cobrança</span>
        <span className="tile-faq-caret" />
      </div>
      <div className="tile-faq-list">
        {items.map((it, i) => (
          <div key={i} className={`tile-faq-item${i === 0 ? " is-open" : ""}`}>
            <div className="tile-faq-q">
              <span className="tile-faq-plus">{i === 0 ? "−" : "+"}</span>
              <span>{it.q}</span>
            </div>
            {i === 0 && it.a && <div className="tile-faq-a">{it.a}</div>}
          </div>
        ))}
      </div>
      <div className="tile-faq-foot">
        <span className="tile-status-dot" />
        <span className="orb-mono">RESPOSTA EM ATÉ 1 DIA ÚTIL</span>
      </div>
    </div>
  )
}
