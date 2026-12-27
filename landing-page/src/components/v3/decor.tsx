"use client"

import React from "react"

export function HeroIlloLeft({ size = 280 }: { size?: number }) {
  return (
    <svg viewBox="0 0 320 320" width={size} aria-hidden="true">
      <defs>
        <pattern id="hil-dots" width="12" height="12" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.55" fill="#D1D5DB" />
        </pattern>
      </defs>
      <rect x="24" y="24" width="272" height="272" fill="url(#hil-dots)" opacity="0.55" />
      <g fill="none" stroke="#0A0A0A" strokeWidth="1.1" strokeLinecap="round" strokeLinejoin="round">
        <g transform="translate(76, 58)">
          <rect x="62" y="-6" width="44" height="14" rx="2" fill="#fff" />
          <line x1="74" y1="1" x2="94" y2="1" strokeWidth="0.9" />
          <rect width="168" height="216" rx="6" fill="#fff" />
          <rect x="14" y="14" width="140" height="188" rx="2" />
          <text x="26" y="36" fontFamily="'JetBrains Mono', monospace" fontSize="6" fill="#0A0A0A" stroke="none" letterSpacing="1.8">CALENDÁRIO · SEM 22</text>
          <line x1="26" y1="46" x2="142" y2="46" strokeWidth="0.7" opacity="0.5" strokeDasharray="2 2" />
          <g transform="translate(26, 60)">
            <rect width="20" height="20" rx="2" fill="#fff" />
            <rect x="4" y="4" width="12" height="8" rx="0.6" fill="#002CF3" stroke="none" />
            <circle cx="7" cy="15" r="1.1" fill="#0A0A0A" stroke="none" />
            <circle cx="12" cy="15" r="1.1" fill="#0A0A0A" stroke="none" />
            <line x1="28" y1="6" x2="84" y2="6" strokeWidth="0.9" />
            <line x1="28" y1="14" x2="68" y2="14" strokeWidth="0.7" opacity="0.5" />
            <rect x="94" y="4" width="24" height="14" rx="7" fill="#002CF3" stroke="none" />
            <path d="M99 11 L102 14 L109 7" stroke="#fff" strokeWidth="1.3" />
          </g>
          <g transform="translate(26, 94)">
            <rect width="20" height="20" rx="2" fill="#fff" />
            <path d="M4 7 L10 12 L16 7" strokeWidth="0.9" />
            <rect x="4" y="7" width="12" height="9" rx="0.8" strokeWidth="0.9" />
            <line x1="28" y1="6" x2="78" y2="6" strokeWidth="0.9" />
            <line x1="28" y1="14" x2="64" y2="14" strokeWidth="0.7" opacity="0.5" />
            <rect x="94" y="4" width="24" height="14" rx="7" fill="#002CF3" stroke="none" />
            <path d="M99 11 L102 14 L109 7" stroke="#fff" strokeWidth="1.3" />
          </g>
          <g transform="translate(26, 128)">
            <rect width="20" height="20" rx="2" fill="#fff" />
            <line x1="5" y1="6" x2="15" y2="6" strokeWidth="0.7" />
            <line x1="5" y1="10" x2="15" y2="10" strokeWidth="0.7" />
            <line x1="5" y1="14" x2="12" y2="14" strokeWidth="0.7" />
            <line x1="28" y1="6" x2="80" y2="6" strokeWidth="0.9" />
            <line x1="28" y1="14" x2="60" y2="14" strokeWidth="0.7" opacity="0.5" />
            <rect x="94" y="4" width="24" height="14" rx="7" fill="#fff" stroke="#0A0A0A" strokeWidth="0.9" />
            <circle cx="100" cy="11" r="1" fill="#0A0A0A" stroke="none" />
            <circle cx="106" cy="11" r="1" fill="#0A0A0A" stroke="none" />
            <circle cx="112" cy="11" r="1" fill="#0A0A0A" stroke="none" />
          </g>
          <line x1="26" y1="174" x2="142" y2="174" strokeWidth="0.7" opacity="0.4" strokeDasharray="2 2" />
          <path d="M26 188 Q40 178 54 188 T82 188 T112 188" stroke="#002CF3" strokeWidth="1.2" />
        </g>
        <g transform="translate(212, 78) rotate(14)">
          <g style={{ animation: "float 4s ease-in-out infinite", transformOrigin: "center" }}>
            <rect x="-46" y="-18" width="92" height="36" rx="3" fill="#fff" stroke="#002CF3" strokeWidth="1.6" />
            <rect x="-42" y="-14" width="84" height="28" rx="2" fill="none" stroke="#002CF3" strokeWidth="0.9" />
            <text x="0" y="4" textAnchor="middle" fontFamily="'JetBrains Mono', monospace" fontSize="12" fontWeight="700" fill="#002CF3" stroke="none" letterSpacing="2">APROVADO</text>
          </g>
        </g>
        <g transform="translate(206, 226) rotate(36)">
          <line x1="0" y1="0" x2="58" y2="0" strokeWidth="1.4" />
          <line x1="0" y1="3" x2="58" y2="3" strokeWidth="1.4" />
          <path d="M58 -2 L70 1.5 L58 5 Z" fill="#002CF3" stroke="#0A0A0A" strokeWidth="1.1" />
          <rect x="2" y="-4" width="14" height="2" rx="0.6" fill="#fff" />
        </g>
        <g stroke="#002CF3" strokeWidth="1">
          <path d="M42 70 L46 66 M42 66 L46 70" />
          <path d="M276 192 L280 188 M276 188 L280 192" />
          <path d="M52 268 L56 264 M52 264 L56 268" />
        </g>
      </g>
    </svg>
  )
}

export function HeroIlloRight({ size = 280 }: { size?: number }) {
  return (
    <svg viewBox="0 0 320 320" width={size} aria-hidden="true">
      <defs>
        <pattern id="hir-dots" width="12" height="12" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.55" fill="#D1D5DB" />
        </pattern>
      </defs>
      <rect x="24" y="24" width="272" height="272" fill="url(#hir-dots)" opacity="0.55" />
      <g fill="none" stroke="#0A0A0A" strokeWidth="1.1" strokeLinecap="round" strokeLinejoin="round">
        <g transform="translate(96, 154)">
          <rect width="128" height="108" rx="6" fill="#fff" />
          <text x="14" y="18" fontFamily="'JetBrains Mono', monospace" fontSize="6" fill="#0A0A0A" stroke="none" letterSpacing="1.8">ETIQUETA · DISPATCH</text>
          <g transform="translate(14, 28)">
            {[0,2,3,5,7,8,11,12,14,16,18,21,23,24,26,29,31,32].map((x,i)=>(
              <rect key={i} x={x*1.5} y="0" width={(i%3===0?1.6:0.9)} height="12" fill="#0A0A0A" />
            ))}
          </g>
          <g transform="translate(14, 54)">
            <text fontFamily="'JetBrains Mono', monospace" fontSize="5" fill="#0A0A0A" stroke="none" letterSpacing="1.4" opacity="0.6">PARA</text>
            <text y="10" fontFamily="'Inter', sans-serif" fontSize="9" fontWeight="600" fill="#002CF3" stroke="none">Canais nativos</text>
          </g>
          <g transform="translate(14, 82)">
            <rect width="22" height="14" rx="7" fill="#002CF3" stroke="none" />
            <text x="11" y="9.5" textAnchor="middle" fontFamily="'JetBrains Mono', monospace" fontSize="6" fontWeight="700" fill="#fff" stroke="none">IG</text>
            <rect x="26" width="22" height="14" rx="7" fill="#002CF3" stroke="none" />
            <text x="37" y="9.5" textAnchor="middle" fontFamily="'JetBrains Mono', monospace" fontSize="6" fontWeight="700" fill="#fff" stroke="none">LI</text>
            <rect x="52" width="34" height="14" rx="7" fill="#fff" stroke="#0A0A0A" strokeWidth="0.9" />
            <text x="69" y="9.5" textAnchor="middle" fontFamily="'JetBrains Mono', monospace" fontSize="6" fontWeight="700" fill="#0A0A0A" stroke="none">E-MAIL</text>
          </g>
          <g transform="translate(114, 18)">
            <text textAnchor="end" fontFamily="'JetBrains Mono', monospace" fontSize="8" fontWeight="700" fill="#0A0A0A" stroke="none">09:42</text>
          </g>
        </g>
        <g transform="translate(50, 64) rotate(-22)">
          <g style={{ animation: "float 3.4s ease-in-out infinite", transformOrigin: "center" }}>
            <path d="M0 18 L46 0 L36 44 L26 32 L36 6 L14 28 Z" fill="#fff" />
            <line x1="26" y1="32" x2="20" y2="42" strokeWidth="0.9" />
            <g transform="translate(-2, 48)">
              <rect width="30" height="14" rx="2" fill="#002CF3" stroke="none" />
              <text x="15" y="9.5" textAnchor="middle" fontFamily="'JetBrains Mono', monospace" fontSize="6" fontWeight="700" fill="#fff" stroke="none" letterSpacing="1">POST</text>
            </g>
          </g>
        </g>
        <g transform="translate(150, 38)">
          <g style={{ animation: "float 3.8s ease-in-out infinite 0.4s", transformOrigin: "center" }}>
            <path d="M0 22 L52 0 L40 50 L30 36 L40 8 L16 32 Z" fill="#fff" />
            <line x1="30" y1="36" x2="24" y2="48" strokeWidth="0.9" />
            <g transform="translate(2, 54)">
              <rect width="40" height="14" rx="2" fill="#002CF3" stroke="none" />
              <text x="20" y="9.5" textAnchor="middle" fontFamily="'JetBrains Mono', monospace" fontSize="6" fontWeight="700" fill="#fff" stroke="none" letterSpacing="1">E-MAIL</text>
            </g>
          </g>
        </g>
        <g transform="translate(244, 66) rotate(22)">
          <g style={{ animation: "float 3.6s ease-in-out infinite 0.8s", transformOrigin: "center" }}>
            <path d="M0 0 L46 18 L32 28 L22 6 L32 32 L10 44 Z" fill="#fff" />
            <line x1="22" y1="6" x2="32" y2="32" strokeWidth="0.9" />
            <g transform="translate(6, 48)">
              <rect width="36" height="14" rx="2" fill="#002CF3" stroke="none" />
              <text x="18" y="9.5" textAnchor="middle" fontFamily="'JetBrains Mono', monospace" fontSize="6" fontWeight="700" fill="#fff" stroke="none" letterSpacing="1">ARTIGO</text>
            </g>
          </g>
        </g>
        <g strokeWidth="0.9" strokeDasharray="2 3" opacity="0.6">
          <path d="M68 124 Q92 142 116 158" />
          <path d="M172 116 Q172 138 172 156" />
          <path d="M252 124 Q230 142 208 158" />
        </g>
        <g transform="translate(260, 280)">
          <circle cx="0" cy="0" r="16" fill="#fff" />
          {[0,3,6,9].map(t => {
            const a = (t / 12) * Math.PI * 2 - Math.PI / 2
            const x1 = Math.cos(a) * 12.5
            const y1 = Math.sin(a) * 12.5
            const x2 = Math.cos(a) * 10
            const y2 = Math.sin(a) * 10
            return <line key={t} x1={x1} y1={y1} x2={x2} y2={y2} strokeWidth="1" />
          })}
          <line x1="0" y1="0" x2="0" y2="-8" strokeWidth="1.1" />
          <line x1="0" y1="0" x2="5" y2="2" strokeWidth="1.1" stroke="#002CF3" />
          <circle cx="0" cy="0" r="1.3" fill="#002CF3" stroke="none" />
        </g>
        <g stroke="#002CF3" strokeWidth="1">
          <path d="M104 64 L108 60 M104 60 L108 64" />
          <path d="M40 192 L44 188 M40 188 L44 192" />
          <path d="M278 200 L282 196 M278 196 L282 200" />
        </g>
      </g>
    </svg>
  )
}

export const SvcIcons: Record<string, () => React.ReactElement> = {
  pauta: () => (
    <svg viewBox="0 0 64 64" width="56" height="56" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <rect x="10" y="14" width="44" height="40" rx="2"/>
      <line x1="10" y1="24" x2="54" y2="24"/>
      <line x1="18" y1="8" x2="18" y2="18"/>
      <line x1="46" y1="8" x2="46" y2="18"/>
      <path d="M20 36 L24 40 L32 32" stroke="#002CF3" strokeWidth="2.2"/>
      <line x1="36" y1="36" x2="48" y2="36"/>
      <path d="M20 46 L24 50 L32 42" stroke="#002CF3" strokeWidth="2.2"/>
      <line x1="36" y1="46" x2="48" y2="46"/>
    </svg>
  ),
  producao: () => (
    <svg viewBox="0 0 64 64" width="56" height="56" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M32 8 Q18 8 18 24 Q18 32 24 38 L24 44 L40 44 L40 38 Q46 32 46 24 Q46 8 32 8 Z"/>
      <line x1="26" y1="48" x2="38" y2="48"/>
      <line x1="28" y1="52" x2="36" y2="52"/>
      <path d="M28 26 Q32 30 36 26" stroke="#002CF3"/>
      <path d="M32 24 L32 38" stroke="#002CF3"/>
      <path d="M10 18 L14 14 M14 18 L10 14" stroke="#002CF3"/>
      <path d="M50 18 L54 14 M54 18 L50 14" stroke="#002CF3"/>
      <path d="M14 38 L18 34"/>
      <path d="M46 38 L50 34"/>
    </svg>
  ),
  entrega: () => (
    <svg viewBox="0 0 64 64" width="56" height="56" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M6 32 L58 8 L46 56 L34 42 L46 14 L18 38 Z"/>
      <line x1="34" y1="42" x2="22" y2="54"/>
      <path d="M4 50 Q12 46 22 50" stroke="#002CF3" strokeDasharray="3 4"/>
      <path d="M4 56 Q10 54 18 56" stroke="#002CF3" strokeDasharray="3 4"/>
    </svg>
  ),
}

export function JourneyIllo() {
  return (
    <svg viewBox="0 0 520 360" width="100%" style={{ maxWidth: 560 }} aria-hidden="true">
      <g fill="none" stroke="#0A0A0A" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <line x1="20" y1="316" x2="500" y2="316"/>
        <g>
          <rect x="56" y="86" width="160" height="120" rx="3"/>
          <line x1="56" y1="206" x2="216" y2="206"/>
          <path d="M118 206 L120 230 L152 230 L154 206"/>
          <line x1="100" y1="232" x2="172" y2="232"/>
          <line x1="68" y1="100" x2="120" y2="100"/>
          <line x1="68" y1="112" x2="160" y2="112" stroke="#002CF3"/>
          <rect x="68" y="124" width="60" height="36" rx="2"/>
          <circle cx="80" cy="138" r="6"/>
          <line x1="92" y1="134" x2="118" y2="134"/>
          <line x1="92" y1="144" x2="112" y2="144"/>
          <rect x="138" y="124" width="60" height="36" rx="2" fill="#002CF3" stroke="#002CF3"/>
          <line x1="68" y1="172" x2="148" y2="172"/>
          <line x1="68" y1="184" x2="190" y2="184"/>
        </g>
        <g>
          <rect x="304" y="86" width="160" height="120" rx="3"/>
          <line x1="304" y1="206" x2="464" y2="206"/>
          <path d="M366 206 L368 230 L400 230 L402 206"/>
          <line x1="348" y1="232" x2="420" y2="232"/>
          <line x1="316" y1="100" x2="380" y2="100" strokeWidth="2.2"/>
          <g transform="translate(316, 116)">
            {[0, 14, 28, 42].map((y, i) => (
              <g key={i} transform={`translate(0,${y})`}>
                <rect width="9" height="9" rx="1"/>
                {i < 3 && <path d="M2 4 L4 6 L7 3" stroke="#002CF3" strokeWidth="1.6"/>}
                <line x1="14" y1="5" x2={50 + i * 14} y2="5"/>
              </g>
            ))}
          </g>
          <g transform="translate(316, 178)">
            <rect width="50" height="20" rx="2" fill="#002CF3" stroke="#002CF3"/>
            <line x1="56" y1="10" x2="120" y2="10"/>
          </g>
        </g>
        <path d="M216 156 Q260 80 304 156" strokeDasharray="3 5" stroke="#002CF3">
          <animate attributeName="stroke-dashoffset" from="0" to="-16" dur="1.2s" repeatCount="indefinite"/>
        </path>
        <g>
          <rect x="-10" y="-8" width="20" height="16" rx="2" fill="#fff" stroke="#0A0A0A"/>
          <line x1="-6" y1="-2" x2="6" y2="-2" stroke="#0A0A0A"/>
          <line x1="-6" y1="2" x2="4" y2="2" stroke="#0A0A0A"/>
          <animateMotion dur="3.2s" repeatCount="indefinite" path="M216 156 Q260 80 304 156"/>
        </g>
        <g transform="translate(60, 250)">
          <rect width="160" height="22" rx="3"/>
          {[10, 26, 42, 58, 74, 90, 106, 122, 138].map((x, i) => (
            <line key={i} x1={x} y1="8" x2={x + 8} y2="8" strokeWidth="1.2"/>
          ))}
        </g>
        <g transform="translate(308, 250)">
          <rect width="160" height="22" rx="3"/>
          {[10, 26, 42, 58, 74, 90, 106, 122, 138].map((x, i) => (
            <line key={i} x1={x} y1="8" x2={x + 8} y2="8" strokeWidth="1.2"/>
          ))}
        </g>
        <g transform="translate(240, 264)">
          <path d="M0 36 L4 56 L28 56 L32 36 Z"/>
          <line x1="0" y1="36" x2="32" y2="36"/>
          <path d="M16 36 Q8 12 14 -2"/>
          <path d="M16 36 Q24 12 20 -2"/>
          <path d="M16 36 Q16 16 28 4"/>
          <circle cx="16" cy="-2" r="2" fill="#002CF3" stroke="none"/>
        </g>
        <g transform="translate(244, 36)">
          <rect width="28" height="34" rx="3"/>
          <path d="M28 6 Q40 8 40 18 Q40 28 28 28"/>
          <path d="M8 -10 Q12 -16 8 -22"/>
          <path d="M18 -10 Q14 -16 18 -22"/>
        </g>
        <g stroke="#002CF3" strokeWidth="1.6">
          <path d="M24 100 L28 96 M24 96 L28 100"/>
          <path d="M492 110 L496 106 M492 106 L496 110"/>
          <path d="M260 60 L264 56 M260 56 L264 60"/>
          <path d="M250 280 L254 276 M250 276 L254 280"/>
        </g>
      </g>
    </svg>
  )
}

export function FaqIllo() {
  return (
    <svg viewBox="0 0 360 360" width="100%" aria-hidden="true">
      <g fill="none" stroke="#0A0A0A" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <g transform="translate(40, 180)">
          <rect width="120" height="140" rx="2"/>
          <line x1="14" y1="20" x2="106" y2="20"/>
          <line x1="14" y1="34" x2="92" y2="34"/>
          <line x1="14" y1="48" x2="100" y2="48"/>
          <line x1="14" y1="62" x2="84" y2="62"/>
          <line x1="14" y1="80" x2="100" y2="80" strokeWidth="2.4"/>
          <line x1="14" y1="98" x2="94" y2="98"/>
          <line x1="14" y1="112" x2="86" y2="112"/>
          <line x1="14" y1="126" x2="100" y2="126"/>
        </g>
        <g transform="translate(200, 100)">
          <rect width="120" height="220" rx="2"/>
          <line x1="14" y1="20" x2="106" y2="20"/>
          <line x1="14" y1="34" x2="92" y2="34"/>
          <line x1="14" y1="50" x2="100" y2="50"/>
          <rect x="14" y="66" width="92" height="60" rx="2" fill="#002CF3" stroke="#002CF3"/>
          <line x1="14" y1="138" x2="100" y2="138"/>
          <line x1="14" y1="152" x2="78" y2="152"/>
          <line x1="14" y1="166" x2="94" y2="166"/>
          <line x1="14" y1="180" x2="92" y2="180"/>
          <line x1="14" y1="194" x2="86" y2="194"/>
        </g>
        <g transform="translate(154, 60)">
          <line x1="0" y1="0" x2="0" y2="260"/>
          <line x1="40" y1="0" x2="40" y2="260"/>
          {[20, 60, 100, 140, 180, 220, 260].map((y, i) => (
            <line key={i} x1="0" y1={y} x2="40" y2={y}/>
          ))}
        </g>
        <g transform="translate(80, 40)" style={{ animation: "float 3s ease-in-out infinite" }}>
          <path d="M32 0 Q18 0 18 16 Q18 24 24 30 L24 36 L40 36 L40 30 Q46 24 46 16 Q46 0 32 0 Z" fill="#fff"/>
          <line x1="26" y1="40" x2="38" y2="40"/>
          <line x1="28" y1="44" x2="36" y2="44"/>
          <path d="M28 18 Q32 22 36 18" stroke="#002CF3"/>
          <line x1="32" y1="16" x2="32" y2="30" stroke="#002CF3"/>
          <path d="M8 18 L4 14 M8 14 L4 18" stroke="#002CF3"/>
          <path d="M62 18 L58 14 M62 14 L58 18" stroke="#002CF3"/>
        </g>
        <g stroke="#002CF3" strokeWidth="1.6">
          <path d="M180 40 L184 36 M180 36 L184 40"/>
          <path d="M310 30 L314 26 M310 26 L314 30"/>
          <path d="M30 90 L34 86 M30 86 L34 90"/>
          <path d="M334 200 L338 196 M334 196 L338 200"/>
        </g>
      </g>
    </svg>
  )
}

export function TilePost() {
  return (
    <svg viewBox="0 0 80 80" width="100%" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <rect x="14" y="10" width="52" height="60" rx="3"/>
      <rect x="22" y="18" width="36" height="22" rx="2" fill="currentColor" opacity="0.18" stroke="none"/>
      <line x1="22" y1="48" x2="58" y2="48"/>
      <line x1="22" y1="56" x2="50" y2="56"/>
      <circle cx="26" cy="64" r="2" fill="currentColor" stroke="none"/>
      <circle cx="34" cy="64" r="2" fill="currentColor" stroke="none"/>
      <circle cx="42" cy="64" r="2" fill="currentColor" stroke="none"/>
    </svg>
  )
}

export function TileMail() {
  return (
    <svg viewBox="0 0 80 80" width="100%" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <rect x="10" y="20" width="60" height="40" rx="3"/>
      <path d="M10 24 L40 46 L70 24"/>
      <circle cx="40" cy="40" r="3" fill="#002CF3" stroke="#002CF3"/>
    </svg>
  )
}

export function TileArticle() {
  return (
    <svg viewBox="0 0 80 80" width="100%" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <rect x="12" y="10" width="56" height="60" rx="2"/>
      <line x1="20" y1="20" x2="52" y2="20" strokeWidth="2.4"/>
      <line x1="20" y1="32" x2="60" y2="32"/>
      <line x1="20" y1="40" x2="60" y2="40"/>
      <line x1="20" y1="48" x2="54" y2="48"/>
      <line x1="20" y1="56" x2="60" y2="56"/>
      <line x1="20" y1="62" x2="44" y2="62"/>
    </svg>
  )
}

export function TileChart() {
  return (
    <svg viewBox="0 0 80 80" width="100%" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <rect x="10" y="12" width="60" height="56" rx="3"/>
      <polyline points="18,56 30,42 40,48 50,30 64,36"/>
      <circle cx="50" cy="30" r="3" fill="#002CF3" stroke="#002CF3"/>
      <line x1="18" y1="64" x2="64" y2="64" strokeWidth="1.2"/>
    </svg>
  )
}

export function ScribbleArrow({ size = 80, color = "#002CF3", flip = false, style }: { size?: number; color?: string; flip?: boolean; style?: React.CSSProperties }) {
  return (
    <svg viewBox="0 0 100 60" width={size} height={size * 0.6} fill="none" stroke={color} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" style={{ transform: flip ? "scaleX(-1)" : "none", ...style }} aria-hidden="true">
      <path d="M4 40 Q20 10 50 22 Q80 32 92 12"/>
      <path d="M84 8 L92 12 L88 20"/>
    </svg>
  )
}

export function SquiggleH({ width = 100, color = "#002CF3", style }: { width?: number; color?: string; style?: React.CSSProperties }) {
  return (
    <svg viewBox="0 0 100 12" width={width} height={width * 0.12} fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" style={style} aria-hidden="true">
      <path d="M2 6 Q12 0 22 6 T42 6 T62 6 T82 6 T98 6"/>
    </svg>
  )
}

export function Sparkle({ size = 16, color = "#002CF3", style }: { size?: number; color?: string; style?: React.CSSProperties }) {
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} style={style} aria-hidden="true">
      <path d="M12 2 L13 11 L22 12 L13 13 L12 22 L11 13 L2 12 L11 11 Z" fill={color}/>
    </svg>
  )
}

export function Arr({ size = 14, color = "currentColor" }: { size?: number; color?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 14 14" fill="none" stroke={color} strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M3 11 L11 3 M11 3 H5 M11 3 V9"/>
    </svg>
  )
}

export function ArrR({ size = 14, color = "currentColor" }: { size?: number; color?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 14 14" fill="none" stroke={color} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M3 7 H11 M8 4 L11 7 L8 10"/>
    </svg>
  )
}

export function ArrL({ size = 14, color = "currentColor" }: { size?: number; color?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 14 14" fill="none" stroke={color} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M11 7 H3 M6 4 L3 7 L6 10"/>
    </svg>
  )
}

type IconName = "ig" | "li" | "x" | "yt" | "mail"

export function IconSocial({ name, size = 16, color = "currentColor" }: { name: IconName; size?: number; color?: string }) {
  const icons: Record<IconName, React.ReactNode> = {
    ig: <g><rect x="3" y="3" width="14" height="14" rx="4"/><circle cx="10" cy="10" r="4"/><circle cx="14.2" cy="5.8" r="0.9" fill={color} stroke="none"/></g>,
    li: <g><rect x="3" y="3" width="14" height="14" rx="2"/><line x1="6.5" y1="9" x2="6.5" y2="14"/><circle cx="6.5" cy="6.5" r="0.8" fill={color} stroke="none"/><path d="M10 14 V9 M10 11 Q10 9 12 9 Q14 9 14 11 V14"/></g>,
    x: <g><line x1="4" y1="4" x2="16" y2="16"/><line x1="16" y1="4" x2="4" y2="16"/></g>,
    yt: <g><rect x="2" y="5" width="16" height="10" rx="3"/><path d="M9 8 L13 10 L9 12 Z" fill={color} stroke="none"/></g>,
    mail: <g><rect x="2.5" y="5" width="15" height="10" rx="1.5"/><path d="M2.5 6 L10 11 L17.5 6"/></g>,
  }
  return (
    <svg width={size} height={size} viewBox="0 0 20 20" fill="none" stroke={color} strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {icons[name]}
    </svg>
  )
}
