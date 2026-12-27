"use client"

import { useState, useEffect } from "react"
import { Logo } from "./Logo"
import { SvcIcons, ArrR, JourneyIllo } from "./decor"
import { TileSocial, TileEmail, TileContent, TileAnalytics, TileBrandDNA } from "./HeroOrbit"
import { PostCardIG, ArticleCard, EmailCard, CarrosselCardLI, HeroFeed } from "./HeroOrbit"

export function Nav() {
  const [scrolled, setScrolled] = useState(false)
  const [active, setActive] = useState("")
  const sectionIds = ["operacao", "sobre", "modelo", "para-quem", "faq"]

  useEffect(() => {
    let raf: number
    const on = () => {
      if (raf) return
      raf = requestAnimationFrame(() => {
        setScrolled(window.scrollY > 30)
        raf = 0
      })
    }
    window.addEventListener("scroll", on, { passive: true })
    return () => window.removeEventListener("scroll", on)
  }, [])

  useEffect(() => {
    const onScroll = () => {
      const probe = 120
      let current = ""
      for (const id of sectionIds) {
        const el = document.getElementById(id)
        if (!el) continue
        const r = el.getBoundingClientRect()
        if (r.top - probe <= 0 && r.bottom - probe > 0) { current = id; break }
      }
      if (!current) {
        for (const id of sectionIds) {
          const el = document.getElementById(id)
          if (!el) continue
          if (el.getBoundingClientRect().top - probe <= 0) current = id
        }
      }
      setActive(current)
    }
    onScroll()
    window.addEventListener("scroll", onScroll, { passive: true })
    window.addEventListener("resize", onScroll)
    return () => { window.removeEventListener("scroll", onScroll); window.removeEventListener("resize", onScroll) }
  }, [])

  const go = (id: string) => (e: React.MouseEvent) => {
    e.preventDefault()
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth" })
  }
  const lnk = (id: string, label: string) => (
    <a href={`#${id}`} onClick={go(id)} className={active === id ? "is-active" : ""}>{label}</a>
  )

  return (
    <header className={`ap-nav${scrolled ? " is-scrolled" : ""}`}>
      <div className="ap-container ap-nav-inner">
        <a href="#top" className="logo" onClick={(e) => { e.preventDefault(); window.scrollTo({ top: 0, behavior: "smooth" }) }} aria-label="auropost">
          <Logo height={20} />
        </a>
        <nav className="ap-nav-links" aria-label="primary">
          {lnk("operacao", "Operação")}
          {lnk("sobre", "Sobre")}
          {lnk("modelo", "Modelo")}
          {lnk("para-quem", "Para quem")}
          {lnk("faq", "FAQ")}
        </nav>
        <div className="ap-nav-right">
          <a href="https://app.auropost.com/login" className="btn btn-ghost cta">Acessar</a>
          <a href="https://app.auropost.com/register" className="btn btn-brand cta">Teste Grátis</a>
        </div>
      </div>
    </header>
  )
}

export function Hero() {
  return (
    <section className="hero hero-orbit-v2" id="top">
      <svg className="hero-arcs" viewBox="0 0 1400 900" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
        <g fill="none" stroke="#EFF1F4" strokeWidth="1">
          <ellipse cx="700" cy="450" rx="220" ry="120" />
          <ellipse cx="700" cy="450" rx="340" ry="190" />
          <ellipse cx="700" cy="450" rx="480" ry="270" />
          <ellipse cx="700" cy="450" rx="640" ry="360" />
          <ellipse cx="700" cy="450" rx="820" ry="460" />
        </g>
        <g fill="none" stroke="#D1D5DB" strokeWidth="1" strokeDasharray="2 4" opacity="0.55">
          <path d="M 240 320 Q 420 220 700 220" />
          <path d="M 1160 320 Q 980 220 700 220" />
          <path d="M 240 600 Q 420 720 700 720" />
          <path d="M 1160 600 Q 980 720 700 720" />
        </g>
      </svg>
      <div className="ap-container hero-stage">
        <div className="hero-orbit-pos orb-pos-tl ap-rev"><PostCardIG /></div>
        <div className="hero-orbit-pos orb-pos-tr ap-rev" style={{ "--ap-delay": "120ms" } as React.CSSProperties}><ArticleCard /></div>
        <div className="hero-orbit-pos orb-pos-ml ap-rev" style={{ "--ap-delay": "200ms" } as React.CSSProperties}><EmailCard /></div>
        <div className="hero-orbit-pos orb-pos-mr ap-rev" style={{ "--ap-delay": "280ms" } as React.CSSProperties}><CarrosselCardLI /></div>
        <div className="hero-center">
          <div className="hero-eyebrow ap-rev">
            <span className="label-mono"></span>
            <span style={{ background: "var(--brand)", borderRadius: "50%", fontSize: "0px", width: "0px", height: "0px" }} />
            <span className="label-mono"></span>
          </div>
          <div className="hero-headline-wrap ap-rev" style={{ "--ap-delay": "100ms" } as React.CSSProperties}>
            <div className="hero-headline-row">
              <span>Você</span>
              <span className="tape b1">Aprova</span>
              <span>.</span>
            </div>
            <div className="hero-headline-row">
              <span>A gente</span>
              <span className="tape b2 has-blue">Entrega</span>
              <span>.</span>
            </div>
          </div>
          <p className="hero-sub ap-rev" style={{ "--ap-delay": "200ms" } as React.CSSProperties}>
            Somos a sua ferramenta de IA para todo o ciclo editorial de sua presença digital, pauta, produção, revisão e entrega. Você só revisa e aprova.
          </p>
          <div className="hero-cta ap-rev" style={{ "--ap-delay": "300ms" } as React.CSSProperties}>
            <a href="#operacao" className="btn btn-outline" onClick={(e) => { e.preventDefault(); document.getElementById("operacao")?.scrollIntoView({ behavior: "smooth" }) }}>
              Saiba Mais <span className="arr"><ArrR /></span>
            </a>
            <a href="https://app.auropost.com/register" className="btn btn-brand">
              Teste Grátis
            </a>
          </div>
          <div className="hero-feed-wrap ap-rev" style={{ "--ap-delay": "420ms" } as React.CSSProperties}>
            <HeroFeed />
            <small className="illo-note is-center">Exemplo ilustrativo. Nomes e números fictícios.</small>
          </div>
        </div>
      </div>
    </section>
  )
}

export function Services() {
  const items = [
    { ic: "pauta", title: "Calendário", body: "Pauta propositiva por canal — cadência, formatos e ângulos. Você aprova em bloco ou ajusta em linha." },
    { ic: "producao", title: "Produção", body: "Sistemas próprios escrevem e ilustram. Revisão editorial humana valida tom, fato e prosódia." },
    { ic: "entrega", title: "Entrega", body: "No formato nativo de cada canal. Pronto para publicar — ou programado direto por nós." },
  ]
  return (
    <div className="services-wrap" id="operacao">
      <div className="ap-container">
        <div className="services-grid">
          {items.map((it, i) => {
            const Ic = SvcIcons[it.ic]
            return (
              <article key={i} className="service-card ap-rev" style={{ "--ap-delay": `${i * 80}ms` } as React.CSSProperties}>
                <div className="ic"><Ic /></div>
                <h3>{it.title}</h3>
                <p>{it.body}</p>
                <a href="#modelo" className="pill" onClick={(e) => { e.preventDefault(); document.getElementById("modelo")?.scrollIntoView({ behavior: "smooth" }) }}>
                  Saiba mais
                </a>
              </article>
            )
          })}
        </div>
      </div>
    </div>
  )
}

export function About() {
  return (
    <section className="ap-section" id="sobre">
      <div className="ap-container">
        <div className="about-grid">
          <div className="about-tiles ap-rev">
            <div className="about-tile is-tall" style={{ gap: "10px", backgroundColor: "rgb(0, 44, 243)", borderWidth: "0px" }}>
              <span className="corner-mark" style={{ fontWeight: "600" }}>SOCIAL</span>
              <div className="ill"><TileSocial /></div>
              <span className="lbl"></span>
            </div>
            <div className="about-tile" style={{ gap: "10px" }}>
              <span className="corner-mark" style={{ fontWeight: "600" }}>EMAIL</span>
              <div className="ill"><TileEmail /></div>
              <span className="lbl">E-mail</span>
            </div>
            <div className="about-tile" style={{ gap: "10px" }}>
              <span className="corner-mark" style={{ fontWeight: "600" }}>CONTEÚDO</span>
              <div className="ill"><TileContent /></div>
              <span className="lbl">Artigo</span>
            </div>
            <div className="about-tile" style={{ gridColumn: "span 2", aspectRatio: "2/1", gap: "10px" }}>
              <span className="corner-mark" style={{ margin: "0px 0px 10px", fontWeight: "600" }}>RESULTADOS</span>
              <div className="ill"><TileAnalytics /></div>
              <span className="lbl">Performance editorial</span>
            </div>
            <small className="illo-note">Exemplo ilustrativo. Nomes e números fictícios.</small>
          </div>
          <div className="about-copy ap-rev" style={{ "--ap-delay": "120ms" } as React.CSSProperties}>
            <h2 style={{ fontSize: "36px" }}>
              <span>Não somos uma agência</span><br />
              <span>típica. Somos os seus</span><br />
              <span>parceiros em</span><br />
              <span className="underline italic" style={{ fontWeight: "600" }}>imaginação</span>{" "}<span>e impacto.</span>
            </h2>
            <p>A AuroPost nasceu da convicção de que marketing não precisa virar software. Operamos uma agência completa de conteúdo — com pessoas que se importam, sistemas que sustentam o ritmo, e uma única promessa: você aprova, a gente entrega.</p>
            <a href="#cta" className="btn btn-outline" onClick={(e) => { e.preventDefault(); document.getElementById("cta")?.scrollIntoView({ behavior: "smooth" }) }}>
              Saiba Mais <span className="arr"><ArrR /></span>
            </a>
          </div>
        </div>
      </div>
    </section>
  )
}

export function Journey() {
  return (
    <section className="ap-section">
      <div className="ap-container">
        <div className="journey-grid">
          <div className="journey-copy ap-rev">
            <h2 style={{ fontSize: "33px" }}>
              Nossa jornada começa entendendo o DNA da sua marca, alinhados a uma busca constante de conteúdo para <b>expandir limitações editoriais</b> e <span className="italic" style={{ fontWeight: "600" }}>entregar resultados notáveis.</span>
            </h2>
          </div>
          <div className="journey-illo ap-rev" style={{ "--ap-delay": "120ms" } as React.CSSProperties}>
            <TileBrandDNA />
          </div>
        </div>
      </div>
    </section>
  )
}
