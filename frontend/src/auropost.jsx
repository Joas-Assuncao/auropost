import { useState } from "react";
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";

/* ─── DESIGN TOKENS (component-registry.tsx) ─────────────────────────
   background:  #0f141a   surface: #1c2027   card: rgba(24,28,35,0.6)
   primary:     #b4c5ff   primaryContainer: #0052dc
   secondary:   #99cdf1   error: #ffb4ab   warning: #ffb59d
   textPrimary: #dfe2ec   textMuted: #8c90a2   border: rgba(66,70,86,0.3)
──────────────────────────────────────────────────────────────────────── */
const T = {
  bg:         "#0f141a",
  surface:    "#1c2027",
  card:       "rgba(24,28,35,0.6)",
  cardSolid:  "#181c23",
  border:     "rgba(66,70,86,0.30)",
  borderMid:  "rgba(66,70,86,0.50)",
  primary:    "#b4c5ff",
  pContainer: "#0052dc",
  pLight:     "#dbe1ff",
  pFg:        "#002a78",
  secondary:  "#99cdf1",
  secDark:    "#00344c",
  txt:        "#dfe2ec",
  txt2:       "#c2c6d9",
  muted:      "#8c90a2",
  success:    "#99cdf1",
  error:      "#ffb4ab",
  warning:    "#ffb59d",
  accent:     "#0061ff",
  hover:      "rgba(38,42,49,0.5)",
  activeNav:  "rgba(38,42,49,0.3)",
};

/* ─── LOGO ───────────────────────────────────────────────────────────── */
const LD=["M802.456 0C802.888.06 802.598-.015 803.199.511 803.359 14.107 802.919 28.239 803.453 41.773c7.39-.129 15.061-.025 22.473-.026.098 8.804.098 17.608.005 26.412l-22.523-.07c-.569 12.675.085 25.747-.236 38.351-.471 18.641 7.382 17.11 22.763 16.652.067 8.768.08 17.536.04 26.304l-4.578.058c-3.03.066-6.06.066-9.09-.005-18.122-.47-34.927-5.913-37.352-26.849-1.526-13.194-.872-28.09-.752-41.48.191-20.849-.574-42.12.098-62.914L802.456 0Z","M719.947 39.345c17.041-1.677 35.399 7.709 43.243 23.041-3.982 2.936-18.714 10.906-23.377 13.508-3.968-6.764-6.914-9.638-15.479-11.086-8.671-2.42-21.29 7.591-10.344 13.852 7.261 4.152 20.462 6.113 28.626 9.358 15.328 6.095 23.639 15.574 21.891 32.892-2.296 22.663-25.494 30.476-45.485 29.06-17.593-.994-33.886-7.911-40.978-25.025 7.372-4.239 15.906-9.766 23.354-13.487 1.5 2.646 2.759 4.955 4.983 7.303 5.162 6.593 23.341 9.554 29.045 2.375 7.124-8.972-8.391-12.954-13.023-14.228-10.9-2.988-23.011-5.867-31.572-12.861-11.879-9.703-11.176-30.719-1.134-41.5 7.973-8.678 18.798-12.361 30.25-13.202Z","M608.201 38.568c30.954-2.178 57.818 21.098 59.994 51.985 2.176 30.887-21.156 57.687-52.114 59.854-30.945 2.166-57.796-21.11-59.972-51.987-2.18-30.879 21.143-57.674 52.092-59.852Zm7.386 84.226c15.639-1.936 26.758-16.138 24.854-31.748-1.905-15.61-16.111-26.737-31.759-24.877-15.706 1.866-26.905 16.102-24.996 31.768 1.908 15.664 16.208 26.807 31.901 24.857Z","M487.451 39.325c37.618-2.78 63.593 28.304 58.503 64.76-3.759 26.956-25.588 46.241-52.804 46.756-12.204.227-23.901-2.442-33.014-11.063-.071 7.205-.075 14.415-.013 21.62.036 9.847-.018 19.693-.151 29.535l-28.969.067-.018-149.593 29.102.07c-.04 3.708.041 7.547.072 11.266 8.88-8.821 15.016-11.452 27.292-13.418Zm1.922 85.284c16.168-.276 29.036-13.598 28.711-29.728-.32-16.13-13.713-28.931-29.877-28.563-16.098.366-28.867 13.662-28.547 29.727.325 16.063 13.611 28.84 29.713 28.564Z","M361.267 38.606c30.813-2.446 57.798 20.449 60.334 51.188 2.536 30.737-20.337 57.729-51.138 60.338-30.918 2.619-58.092-20.306-60.636-51.163-2.544-30.856 20.508-57.908 51.44-60.363Zm8.711 84.037c15.6-2.277 26.4-16.736 24.136-32.301-2.265-15.567-16.74-26.361-32.344-24.121-15.632 2.245-26.474 16.717-24.205 32.312 2.269 15.596 16.788 26.392 32.413 24.11Z","M286.37 40.109c3.812-.44 9.765-.142 13.734-.018.346 7.862.282 19.039.021 26.88-22.789-2.996-37.747 5.141-37.634 29.811.022 4.87 0 9.983.007 14.871.055 12.062.032 24.123-.066 36.185-8.674-.071-17.349-.053-26.023.054l-1.591-.16c-1.287-2.211-.532-6.628-.55-9.292-.053-7.725-.028-15.458-.03-23.183l-.034-73.972c8.863-.37 19.317-.102 28.296-.09-.021 4.04-.017 8.081.013 12.121 6.753-8.459 13.358-11.594 23.857-13.207Z","M123.614 41.371c9.567-.06 19.135-.058 28.703.005.345 14.892-.289 29.958-.019 44.859.167 9.252-1.792 24.806 5.006 31.927 8.271 8.67 24.813 7.885 33.02-.559 8.369-8.608 6.227-23.988 6.21-35.336l-.004-40.542c8.926-.605 18.99.439 28.223-.253l-.036 36.985-.031 69.861-28.134.049-.078-9.509c-2.171 1.891-4.303 3.711-6.72 5.287-15.092 9.838-39.337 6.965-52.471-4.839-5.3-4.759-9.172-10.899-11.182-17.727-3.43-11.471-2.089-21.505-2.385-33.129-.385-15.134.7-32.208-.102-47.099Z","M52.27 40.191c19.458-.691 41.917-.032 61.605.017-8.875 14.265-31.498 20.657-47.231 23.535-10.797 1.833-21.138 1.317-29.75 9.222-19.122 17.551-7.858 49.097 18.248 50.264 7.764.4 15.37-2.291 21.148-7.485 9.093-8.31 9.263-17.451 9.552-29.964.49-19.518 12-21.494 28.022-20.392.296 26.517.356 55.083-.059 81.524l-28.037.027-.034-9.731c-7.698 6.397-13.382 9.647-23.575 10.916-14.371 1.794-30.106-2.517-41.526-11.36C9.29 128.885 2.008 115.824.425 101.529-3.446 68.023 19.552 43.591 52.27 40.19Z"];
const Logo = ({ color = T.txt, width = 88 }) => (
  <svg width={width} viewBox="0 0 826 191" fill="none">{LD.map((d,i) => <path key={i} d={d} fill={color}/>)}</svg>
);

/* ─── PRIMITIVES ─────────────────────────────────────────────────────── */

// Badge — uppercase bold, from badgeVariants
function Badge({ variant = "default", size = "sm", children }) {
  const v = {
    default:     { bg:`rgba(180,197,255,0.1)`,  border:`rgba(180,197,255,0.25)`, text:T.primary },
    success:     { bg:`rgba(153,205,241,0.1)`,  border:`rgba(153,205,241,0.25)`, text:T.success },
    error:       { bg:`rgba(255,180,171,0.1)`,  border:`rgba(255,180,171,0.25)`, text:T.error   },
    warning:     { bg:`rgba(255,181,157,0.1)`,  border:`rgba(255,181,157,0.25)`, text:T.warning },
    secondary:   { bg:`rgba(153,205,241,0.1)`,  border:`rgba(153,205,241,0.25)`, text:T.secondary },
    outline:     { bg:"transparent",             border:T.border,                 text:T.muted   },
    generating:  { bg:`rgba(255,181,157,0.1)`,  border:`rgba(255,181,157,0.25)`, text:T.warning },
    scheduled:   { bg:`rgba(180,197,255,0.12)`, border:`rgba(180,197,255,0.3)`,  text:T.primary },
    approved:    { bg:`rgba(153,205,241,0.1)`,  border:`rgba(153,205,241,0.25)`, text:T.success },
    failed:      { bg:`rgba(255,180,171,0.1)`,  border:`rgba(255,180,171,0.25)`, text:T.error   },
    published:   { bg:`rgba(153,205,241,0.08)`, border:`rgba(153,205,241,0.2)`,  text:T.secondary },
    muted:       { bg:`rgba(140,144,162,0.1)`,  border:`rgba(140,144,162,0.2)`,  text:T.muted   },
  }[variant] || { bg:`rgba(180,197,255,0.1)`, border:`rgba(180,197,255,0.25)`, text:T.primary };
  const pad = size === "sm" ? "2px 7px" : "4px 10px";
  const fs  = size === "sm" ? 10 : 11;
  return (
    <span style={{ display:"inline-flex", alignItems:"center", gap:4, padding:pad, borderRadius:size==="sm"?4:99, border:`1px solid ${v.border}`, background:v.bg, color:v.text, fontSize:fs, fontWeight:700, letterSpacing:".07em", textTransform:"uppercase", lineHeight:"16px", whiteSpace:"nowrap" }}>
      {children}
    </span>
  );
}

// Button — from buttonVariants
function Btn({ variant="secondary", size="sm", icon, children, onClick, style:sx={} }) {
  const v = {
    primary:   { bg:T.pContainer,  border:T.pContainer,  color:"#fff",    shadow:`0 4px 14px rgba(0,82,220,0.35)` },
    secondary: { bg:"rgba(28,32,39,0.7)", border:T.border, color:T.txt,   shadow:"none" },
    ghost:     { bg:"transparent",  border:"transparent", color:T.muted,   shadow:"none" },
    danger:    { bg:`rgba(255,180,171,0.1)`, border:`rgba(255,180,171,0.3)`, color:T.error, shadow:"none" },
    success:   { bg:`rgba(153,205,241,0.1)`, border:`rgba(153,205,241,0.3)`, color:T.success, shadow:"none" },
    purple:    { bg:`rgba(180,197,255,0.1)`, border:`rgba(180,197,255,0.3)`, color:T.primary, shadow:"none" },
  }[variant] || {};
  const pad = size === "sm" ? "5px 12px" : "8px 16px";
  return (
    <button onClick={onClick} style={{ display:"inline-flex", alignItems:"center", justifyContent:"center", gap:6, padding:pad, borderRadius:8, border:`1px solid ${v.border}`, background:v.bg, color:v.color, fontSize:13, fontWeight:700, fontFamily:"inherit", cursor:"pointer", boxShadow:v.shadow, lineHeight:"20px", whiteSpace:"nowrap", transition:"all 0.15s", ...sx }}>
      {icon}{children}
    </button>
  );
}

// Card — glass morphism from cardVariants
function Card({ children, style:sx={}, interactive=false }) {
  return (
    <div style={{ background:T.card, backdropFilter:"blur(16px)", WebkitBackdropFilter:"blur(16px)", border:`1px solid ${T.border}`, borderRadius:12, ...sx }}>
      {children}
    </div>
  );
}

// Channel icon
const CH = {
  instagram:{ bg:"linear-gradient(135deg,#F58529,#E1306C,#833AB4)", label:"Instagram" },
  linkedin: { bg:"#0A66C2", label:"LinkedIn"  },
  facebook: { bg:"#1877F2", label:"Facebook"  },
  tiktok:   { bg:"#111",    label:"TikTok"    },
  email:    { bg:"#4F46E5", label:"E-mail"    },
  blog:     { bg:"#D97706", label:"Blog"      },
  multi:    { bg:`linear-gradient(135deg,${T.pContainer},${T.primary})`, label:"Multi-canal" },
};
const CH_ICONS = {
  instagram: <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.5"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1.2" fill="white" stroke="none"/></svg>,
  linkedin:  <svg width="10" height="10" viewBox="0 0 24 24" fill="#fff"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>,
  facebook:  <svg width="10" height="10" viewBox="0 0 24 24" fill="#fff"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>,
  tiktok:    <svg width="10" height="10" viewBox="0 0 24 24" fill="#fff"><path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-5.77 0 2.89 2.89 0 0 1 2.89-2.89c.28 0 .54.04.79.1V9.01a6.34 6.34 0 0 0-6.13 6.29 6.34 6.34 0 0 0 12.67 0V9.37a8.24 8.24 0 0 0 4.82 1.54V7.46a4.85 4.85 0 0 1-1.05-.77z"/></svg>,
  email:     <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.5"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>,
  blog:      <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>,
  multi:     <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.5"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>,
};
function ChIcon({ ch, size=20 }) {
  return (
    <div style={{ width:size, height:size, borderRadius:6, background:CH[ch]?.bg, display:"flex", alignItems:"center", justifyContent:"center", flexShrink:0, boxShadow:"0 2px 8px rgba(0,0,0,0.3)" }}>
      {CH_ICONS[ch]}
    </div>
  );
}

// Skeleton
function Skel({ w="100%", h=12, mb=6 }) {
  return <div style={{ width:w, height:h, borderRadius:6, background:`rgba(66,70,86,0.3)`, marginBottom:mb, animation:"pulse 1.4s ease-in-out infinite" }}/>;
}

/* ─── SIDEBAR ────────────────────────────────────────────────────────── */
const NAV = [
  { id:"dashboard",    label:"Dashboard",       badge:null,
    icon:<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg> },
  { id:"calendar",     label:"Calendário",      badge:null,
    icon:<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg> },
  { id:"pipeline",     label:"Pipeline",        badge:"14",
    icon:<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><rect x="3" y="3" width="5" height="18" rx="1"/><rect x="10" y="6" width="5" height="12" rx="1"/><rect x="17" y="4" width="5" height="15" rx="1"/></svg> },
  { id:"ideias",       label:"Banco de Ideias", badge:null,
    icon:<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg> },
  { id:"briefs",       label:"Briefs",          badge:"3",
    icon:<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg> },
];
const NAV2 = [
  { id:"analytics", label:"Analytics", icon:<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg> },
  { id:"publicados", label:"Publicados", icon:<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg> },
  { id:"config", label:"Configurações", icon:<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><circle cx="12" cy="12" r="3"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M4.93 4.93a10 10 0 0 0 0 14.14"/></svg> },
];

function Sidebar({ active, onNav }) {
  return (
    <aside style={{
      width:240, flexShrink:0,
      background:"rgba(24,28,35,0.6)", backdropFilter:"blur(20px)", WebkitBackdropFilter:"blur(20px)",
      borderRight:`1px solid ${T.border}`,
      boxShadow:"16px 0 32px rgba(0,0,0,0.4)",
      display:"flex", flexDirection:"column",
    }}>
      {/* Logo */}
      <div style={{ padding:"20px 20px 16px", borderBottom:`1px solid ${T.border}` }}>
        <Logo color={T.txt} width={92}/>
      </div>
      {/* Client */}
      <div style={{ padding:"12px 12px 6px" }}>
        <div style={{ display:"flex", alignItems:"center", gap:9, padding:"9px 10px", borderRadius:10, border:`1px solid ${T.border}`, background:"rgba(255,255,255,0.03)", cursor:"pointer" }}>
          <div style={{ width:30, height:30, borderRadius:8, background:`rgba(180,197,255,0.1)`, border:`1px solid rgba(180,197,255,0.2)`, display:"flex", alignItems:"center", justifyContent:"center", flexShrink:0 }}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke={T.primary} strokeWidth="2"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
          </div>
          <div style={{ flex:1, minWidth:0 }}>
            <div style={{ fontSize:13, fontWeight:600, color:T.txt, overflow:"hidden", textOverflow:"ellipsis", whiteSpace:"nowrap" }}>Techwave Solutions</div>
            <div style={{ fontSize:11, color:T.muted }}>Growth Plan</div>
          </div>
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="2"><polyline points="6 9 12 15 18 9"/></svg>
        </div>
      </div>
      {/* Nav */}
      <nav style={{ flex:1, padding:"6px 12px", overflowY:"auto" }}>
        {NAV.map(n => {
          const isActive = n.id === active;
          return (
            <div key={n.id} onClick={() => onNav(n.id)} style={{
              display:"flex", alignItems:"center", gap:10, padding:"9px 10px",
              borderRadius:8, cursor:"pointer", marginBottom:1,
              background: isActive ? T.activeNav : "transparent",
              borderRight: isActive ? `2px solid ${T.pContainer}` : "2px solid transparent",
              color: isActive ? T.primary : T.muted,
              fontWeight: isActive ? 700 : 500, fontSize:14,
            }}>
              <span style={{ color: isActive ? T.primary : T.muted, flexShrink:0, display:"flex" }}>{n.icon}</span>
              <span style={{ flex:1 }}>{n.label}</span>
              {n.badge && <span style={{ fontSize:10, fontWeight:700, background:`rgba(180,197,255,0.15)`, color:T.primary, padding:"1px 7px", borderRadius:99 }}>{n.badge}</span>}
            </div>
          );
        })}
        <div style={{ height:1, background:T.border, margin:"10px 0" }}/>
        <div style={{ fontSize:10, fontWeight:700, color:T.muted, padding:"4px 10px 6px", textTransform:"uppercase", letterSpacing:".08em" }}>Workspace</div>
        {NAV2.map(n => (
          <div key={n.id} style={{ display:"flex", alignItems:"center", gap:10, padding:"9px 10px", borderRadius:8, cursor:"pointer", color:T.muted, fontWeight:500, fontSize:14, marginBottom:1 }}>
            <span style={{ flexShrink:0, display:"flex" }}>{n.icon}</span>
            {n.label}
          </div>
        ))}
      </nav>
      {/* User */}
      <div style={{ padding:"12px", borderTop:`1px solid ${T.border}` }}>
        <div style={{ display:"flex", alignItems:"center", gap:9, padding:"8px 10px", borderRadius:8, cursor:"pointer" }}>
          <div style={{ width:32, height:32, borderRadius:"50%", background:T.pContainer, color:"#fff", fontSize:12, fontWeight:700, display:"flex", alignItems:"center", justifyContent:"center", flexShrink:0 }}>H</div>
          <div style={{ flex:1, minWidth:0 }}>
            <div style={{ fontSize:13, fontWeight:600, color:T.txt }}>Higor</div>
            <div style={{ fontSize:11, color:T.muted, overflow:"hidden", textOverflow:"ellipsis", whiteSpace:"nowrap" }}>higor@auropost.com</div>
          </div>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="2"><circle cx="12" cy="5" r="1" fill={T.muted}/><circle cx="12" cy="12" r="1" fill={T.muted}/><circle cx="12" cy="19" r="1" fill={T.muted}/></svg>
        </div>
      </div>
    </aside>
  );
}

/* ─── TOPBAR ─────────────────────────────────────────────────────────── */
function Topbar({ title, sub, children }) {
  return (
    <div style={{ height:64, display:"flex", alignItems:"center", gap:12, padding:"0 24px", background:"rgba(15,20,26,0.8)", backdropFilter:"blur(12px)", borderBottom:`1px solid ${T.border}`, flexShrink:0 }}>
      <div>
        <h1 style={{ fontSize:18, fontWeight:700, color:T.txt, lineHeight:"26px" }}>{title}</h1>
        {sub && <p style={{ fontSize:13, color:T.muted, lineHeight:"18px" }}>{sub}</p>}
      </div>
      <div style={{ flex:1 }}/>
      {children}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════════════
   SCREEN 1 — DASHBOARD
═══════════════════════════════════════════════════════════════════════ */
const engData=[{m:"Dez",reach:2100,eng:810},{m:"Jan",reach:2800,eng:1020},{m:"Fev",reach:3200,eng:1340},{m:"Mar",reach:3900,eng:1580},{m:"Abr",reach:4600,eng:1920},{m:"Mai",reach:5380,eng:2340}];
const volData=[{ch:"Instagram",n:12,color:"#E1306C"},{ch:"LinkedIn",n:9,color:"#0A66C2"},{ch:"E-mail",n:6,color:"#4F46E5"},{ch:"Facebook",n:4,color:"#1877F2"},{ch:"TikTok",n:3,color:"#111"},{ch:"Blog",n:2,color:"#D97706"}];
const topContent=[
  {ch:"instagram",type:"Carrossel",title:"7 passos para modernizar a TI sem parar operações",reach:"18.4k",eng:"9.2%",bv:94},
  {ch:"linkedin",type:"Artigo",title:"O futuro do DevOps em PMEs brasileiras",reach:"12.1k",eng:"7.8%",bv:96},
  {ch:"instagram",type:"Post",title:"Transformação digital não é sobre tecnologia",reach:"9.8k",eng:"11.4%",bv:89},
  {ch:"email",type:"Newsletter",title:"Digest semanal — semana 18",reach:"4.2k",eng:"38.2%",bv:91},
  {ch:"linkedin",type:"Post",title:"Cibersegurança proativa em médias empresas",reach:"7.3k",eng:"6.1%",bv:96},
];
const pipeRows=[
  {label:"Gerando",n:3,color:T.warning,pct:8},{label:"Revisão",n:4,color:T.primary,pct:11},
  {label:"Aprovado",n:3,color:T.success,pct:8},{label:"Agendado",n:2,color:"#c084fc",pct:6},
  {label:"Publicado",n:18,color:T.success,pct:50},{label:"Falha",n:1,color:T.error,pct:3},
];
const actItems=[
  {type:"approve",ch:"linkedin",main:"Artigo aprovado por Marina R.",sub:"O futuro do DevOps em PMEs",time:"há 12 min"},
  {type:"publish",ch:"instagram",main:"Carrossel publicado com sucesso",sub:"7 passos para modernizar a TI",time:"há 43 min"},
  {type:"review",ch:"email",main:"Newsletter entregue para revisão",sub:"Digest semanal — semana 19",time:"há 1h"},
  {type:"score",ch:"linkedin",main:"Brand Voice Score alto detectado",sub:"BV 96 — Cibersegurança proativa",time:"há 2h"},
  {type:"gen",ch:"instagram",main:"3 peças novas sendo geradas",sub:"Conteúdo da semana 20 iniciado",time:"há 3h"},
];
const actIcons={
  approve:<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.success} strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>,
  publish:<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.primary} strokeWidth="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>,
  review: <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.warning} strokeWidth="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>,
  score:  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#c084fc" strokeWidth="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>,
  gen:    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>,
};
function DashChart({active,payload,label}){
  if(!active||!payload?.length)return null;
  return(<div style={{background:T.cardSolid,border:`1px solid ${T.border}`,borderRadius:8,padding:"10px 14px",fontSize:12}}>
    <div style={{fontWeight:700,color:T.txt,marginBottom:6}}>{label}</div>
    {payload.map((p,i)=>(<div key={i} style={{display:"flex",alignItems:"center",gap:6,color:T.txt2,marginBottom:2}}><div style={{width:8,height:8,borderRadius:"50%",background:p.color}}/>{p.name}: <span style={{fontWeight:700,color:T.txt}}>{Number(p.value).toLocaleString()}</span></div>))}
  </div>);
}
const kpiData=[
  {label:"Peças entregues",value:"36",sub:"este mês",trend:"+12",up:true,icon:<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke={T.primary} strokeWidth="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>,iconBg:`rgba(180,197,255,0.1)`,iconBdr:`rgba(180,197,255,0.2)`},
  {label:"Alcance total",value:"54.8k",sub:"vs 41.2k anterior",trend:"+33%",up:true,icon:<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke={T.success} strokeWidth="1.8"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>,iconBg:`rgba(153,205,241,0.1)`,iconBdr:`rgba(153,205,241,0.2)`},
  {label:"Engajamento médio",value:"8.4%",sub:"vs 6.1% anterior",trend:"+2.3pp",up:true,icon:<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#c084fc" strokeWidth="1.8"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>,iconBg:`rgba(192,132,252,0.1)`,iconBdr:`rgba(192,132,252,0.2)`},
  {label:"Brand Voice Score",value:"91.2",sub:"média do mês",trend:"+4.1",up:true,icon:<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke={T.warning} strokeWidth="1.8"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>,iconBg:`rgba(255,181,157,0.1)`,iconBdr:`rgba(255,181,157,0.2)`},
];
function DashboardScreen() {
  const [period,setPeriod]=useState("30d");
  return(
    <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>
      <Topbar title="Dashboard" sub="Techwave Solutions · Maio 2026">
        <div style={{display:"flex",border:`1px solid ${T.border}`,borderRadius:8,overflow:"hidden"}}>
          {[["7d","7 dias"],["30d","30 dias"],["90d","90 dias"]].map(([v,l],i)=>(
            <div key={v} onClick={()=>setPeriod(v)} style={{padding:"5px 13px",cursor:"pointer",fontSize:13,fontWeight:period===v?700:500,background:period===v?T.hover:"transparent",color:period===v?T.txt:T.muted,borderLeft:i>0?`1px solid ${T.border}`:"none"}}>
              {l}
            </div>
          ))}
        </div>
        <Btn variant="secondary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="6 9 12 15 18 9"/></svg>}>Exportar</Btn>
        <Btn variant="primary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>}>Nova peça</Btn>
      </Topbar>
      <div style={{flex:1,overflowY:"auto",padding:"20px 24px",display:"flex",flexDirection:"column",gap:18}}>
        {/* KPIs */}
        <div style={{display:"grid",gridTemplateColumns:"repeat(4,1fr)",gap:14}}>
          {kpiData.map((k,i)=>(
            <Card key={i} style={{padding:"16px 18px"}}>
              <div style={{display:"flex",alignItems:"flex-start",justifyContent:"space-between",marginBottom:12}}>
                <div style={{width:38,height:38,borderRadius:8,background:k.iconBg,border:`1px solid ${k.iconBdr}`,display:"flex",alignItems:"center",justifyContent:"center"}}>{k.icon}</div>
                <Badge variant={k.up?"success":"error"} size="sm">{k.up?"↑":"↓"} {k.trend}</Badge>
              </div>
              <div style={{fontSize:26,fontWeight:700,color:T.txt,letterSpacing:"-.5px",lineHeight:"34px"}}>{k.value}</div>
              <div style={{fontSize:13,fontWeight:600,color:T.txt2,marginTop:2}}>{k.label}</div>
              <div style={{fontSize:11,color:T.muted,marginTop:2}}>{k.sub}</div>
            </Card>
          ))}
        </div>
        {/* Chart + Pipeline */}
        <div style={{display:"grid",gridTemplateColumns:"1fr 300px",gap:14}}>
          <Card style={{padding:"16px 20px 20px"}}>
            <div style={{display:"flex",alignItems:"flex-start",justifyContent:"space-between",marginBottom:14}}>
              <div><div style={{fontSize:14,fontWeight:600,color:T.txt}}>Alcance & Engajamento</div><div style={{fontSize:12,color:T.muted,marginTop:2}}>Últimos 6 meses</div></div>
              <div style={{display:"flex",gap:14}}>
                {[[T.pContainer,"Alcance"],[T.success,"Engajamento"]].map(([col,n])=>(<div key={n} style={{display:"flex",alignItems:"center",gap:5,fontSize:12,color:T.muted}}><div style={{width:7,height:7,borderRadius:"50%",background:col}}/>{n}</div>))}
              </div>
            </div>
            <div style={{height:200}}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={engData} margin={{top:4,right:4,bottom:0,left:-20}}>
                  <CartesianGrid strokeDasharray="3 3" stroke={T.border} vertical={false}/>
                  <XAxis dataKey="m" tick={{fontSize:11,fill:T.muted}} axisLine={false} tickLine={false}/>
                  <YAxis tick={{fontSize:10,fill:T.muted}} axisLine={false} tickLine={false} tickFormatter={v=>v>=1000?`${v/1000}k`:v}/>
                  <Tooltip content={<DashChart/>}/>
                  <Line type="monotone" dataKey="reach" name="Alcance" stroke={T.pContainer} strokeWidth={2} dot={{r:3,fill:T.pContainer,strokeWidth:0}} activeDot={{r:5}}/>
                  <Line type="monotone" dataKey="eng" name="Engajamento" stroke={T.success} strokeWidth={2} dot={{r:3,fill:T.success,strokeWidth:0}} activeDot={{r:5}}/>
                </LineChart>
              </ResponsiveContainer>
            </div>
          </Card>
          <Card style={{padding:"16px 18px 18px"}}>
            <div style={{fontSize:14,fontWeight:600,color:T.txt,marginBottom:4}}>Status do Pipeline</div>
            <div style={{fontSize:12,color:T.muted,marginBottom:14}}>Distribuição do mês</div>
            {pipeRows.map((r,i)=>(
              <div key={i} style={{marginBottom:i<pipeRows.length-1?11:0}}>
                <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:5}}>
                  <div style={{display:"flex",alignItems:"center",gap:7}}><div style={{width:6,height:6,borderRadius:"50%",background:r.color}}/><span style={{fontSize:12,color:T.txt2}}>{r.label}</span></div>
                  <span style={{fontSize:12,fontWeight:700,color:T.txt}}>{r.n}</span>
                </div>
                <div style={{height:3,borderRadius:99,background:T.border,overflow:"hidden"}}><div style={{height:"100%",width:`${r.pct}%`,borderRadius:99,background:r.color}}/></div>
              </div>
            ))}
            <div style={{marginTop:14,paddingTop:14,borderTop:`1px solid ${T.border}`,display:"flex",justifyContent:"space-between"}}><span style={{fontSize:12,color:T.muted}}>Total</span><span style={{fontSize:14,fontWeight:700,color:T.txt}}>36 peças</span></div>
          </Card>
        </div>
        {/* Volume + Top */}
        <div style={{display:"grid",gridTemplateColumns:"240px 1fr",gap:14}}>
          <Card style={{padding:"16px 18px 16px"}}>
            <div style={{fontSize:14,fontWeight:600,color:T.txt,marginBottom:4}}>Volume por canal</div>
            <div style={{fontSize:12,color:T.muted,marginBottom:10}}>Peças publicadas</div>
            <div style={{height:190}}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={volData} layout="vertical" margin={{top:0,right:8,bottom:0,left:4}}>
                  <CartesianGrid strokeDasharray="3 3" stroke={T.border} horizontal={false}/>
                  <XAxis type="number" tick={{fontSize:10,fill:T.muted}} axisLine={false} tickLine={false}/>
                  <YAxis type="category" dataKey="ch" width={65} tick={{fontSize:11,fill:T.txt2}} axisLine={false} tickLine={false}/>
                  <Tooltip content={<DashChart/>} cursor={{fill:`rgba(66,70,86,0.2)`}}/>
                  <Bar dataKey="n" name="Peças" radius={[0,4,4,0]} barSize={12}>{volData.map((e,i)=><Cell key={i} fill={e.color}/>)}</Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>
          <Card style={{padding:"0 0 8px"}}>
            <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",padding:"16px 20px 0",marginBottom:12}}>
              <div><div style={{fontSize:14,fontWeight:600,color:T.txt}}>Top conteúdos do mês</div><div style={{fontSize:12,color:T.muted,marginTop:2}}>Ordenado por alcance</div></div>
              <Btn variant="ghost" style={{fontSize:12,padding:"3px 8px",color:T.primary}}>Ver todos</Btn>
            </div>
            <div style={{display:"grid",gridTemplateColumns:"1fr 72px 72px 52px",padding:"0 20px 8px",borderBottom:`1px solid ${T.border}`}}>
              {["Peça","Alcance","Eng.","BV"].map((h,i)=>(<div key={i} style={{fontSize:10,fontWeight:700,color:T.muted,textTransform:"uppercase",letterSpacing:".06em",textAlign:i>0?"right":"left"}}>{h}</div>))}
            </div>
            {topContent.map((item,i)=>{
              const bvV=item.bv>=90?"success":item.bv>=80?"warning":"error";
              return(<div key={i} style={{display:"grid",gridTemplateColumns:"1fr 72px 72px 52px",padding:"9px 20px",borderBottom:i<topContent.length-1?`1px solid rgba(66,70,86,0.15)`:"none",alignItems:"center"}}>
                <div style={{display:"flex",alignItems:"center",gap:8,minWidth:0}}><ChIcon ch={item.ch} size={20}/>
                  <div style={{minWidth:0}}><div style={{fontSize:13,fontWeight:500,color:T.txt,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{item.title}</div><div style={{fontSize:11,color:T.muted,marginTop:1}}>{item.type}</div></div>
                </div>
                <div style={{textAlign:"right",fontSize:13,fontWeight:700,color:T.txt2}}>{item.reach}</div>
                <div style={{textAlign:"right",fontSize:13,color:T.muted}}>{item.eng}</div>
                <div style={{textAlign:"right"}}><Badge variant={bvV} size="sm">{item.bv}</Badge></div>
              </div>);
            })}
          </Card>
        </div>
        {/* Activity */}
        <Card style={{padding:"0 0 8px"}}>
          <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",padding:"16px 20px 0",marginBottom:12}}>
            <div><div style={{fontSize:14,fontWeight:600,color:T.txt}}>Atividade recente</div><div style={{fontSize:12,color:T.muted,marginTop:2}}>Últimas 24h do pipeline</div></div>
            <Btn variant="ghost" style={{fontSize:12,padding:"3px 8px",color:T.primary}}>Ver tudo</Btn>
          </div>
          {actItems.map((a,i)=>(
            <div key={i} style={{display:"flex",alignItems:"center",gap:12,padding:"9px 20px",borderBottom:i<actItems.length-1?`1px solid rgba(66,70,86,0.15)`:"none"}}>
              <div style={{width:30,height:30,borderRadius:8,background:T.hover,border:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"center",flexShrink:0}}>{actIcons[a.type]}</div>
              <div style={{width:7,height:7,borderRadius:"50%",background:CH[a.ch]?.bg,flexShrink:0}}/>
              <div style={{flex:1,minWidth:0}}><div style={{fontSize:13,fontWeight:500,color:T.txt}}>{a.main}</div><div style={{fontSize:11,color:T.muted,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{a.sub}</div></div>
              <span style={{fontSize:11,color:T.muted,whiteSpace:"nowrap"}}>{a.time}</span>
            </div>
          ))}
        </Card>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════════════
   SCREEN 2 — CALENDAR
═══════════════════════════════════════════════════════════════════════ */
const CAL_EVENTS={
  1:[{ch:"linkedin",type:"Post",title:"Segurança em cloud: 3 mitos",status:"published"}],
  4:[{ch:"instagram",type:"Carrossel",title:"7 passos para modernizar TI",status:"published"},{ch:"email",type:"Newsletter",title:"Digest semana 18",status:"published"}],
  6:[{ch:"instagram",type:"Story",title:"Bastidores do time técnico",status:"review"},{ch:"linkedin",type:"Post",title:"Automação inteligente e times de TI",status:"review"}],
  7:[{ch:"linkedin",type:"Post",title:"Vaga: DevOps Sênior",status:"scheduled"},{ch:"instagram",type:"Carrossel",title:"Modernização de TI",status:"scheduled"}],
  8:[{ch:"email",type:"Sequência",title:"Onboarding — Email 3",status:"scheduled"}],
  11:[{ch:"instagram",type:"Post",title:"Case: migração cloud em 30 dias",status:"approved"},{ch:"linkedin",type:"Post",title:"KPIs para CTOs",status:"approved"}],
  12:[{ch:"email",type:"Newsletter",title:"Digest semana 19",status:"approved"}],
  14:[{ch:"linkedin",type:"Artigo",title:"Cibersegurança proativa",status:"approved"}],
  15:[{ch:"instagram",type:"Carrossel",title:"Tendências tech 2026",status:"approved"},{ch:"tiktok",type:"Vídeo",title:"Cloud em 60 segundos",status:"approved"}],
  19:[{ch:"instagram",type:"Story",title:"#BehindTheCode",status:"approved"},{ch:"linkedin",type:"Post",title:"ROI real de automação",status:"approved"}],
  22:[{ch:"linkedin",type:"Artigo",title:"Infraestrutura como código",status:"approved"},{ch:"blog",type:"Artigo",title:"Transformação digital industrial",status:"approved"}],
  26:[{ch:"email",type:"Newsletter",title:"Digest semana 21",status:"approved"}],
  29:[{ch:"instagram",type:"Post",title:"Encerramento maio",status:"approved"},{ch:"linkedin",type:"Artigo",title:"Relatório mensal",status:"approved"}],
};
const CAL_STATUS={
  published:{dot:"#067647",bg:`rgba(153,205,241,0.1)`,bdr:`rgba(153,205,241,0.25)`,text:T.success,label:"Publicado"},
  scheduled:{dot:"#7c3aed",bg:`rgba(180,197,255,0.12)`,bdr:`rgba(180,197,255,0.3)`,text:T.primary,label:"Agendado"},
  approved: {dot:T.pContainer,bg:`rgba(180,197,255,0.1)`,bdr:`rgba(180,197,255,0.2)`,text:T.primary,label:"Aprovado"},
  review:   {dot:T.warning,bg:`rgba(255,181,157,0.1)`,bdr:`rgba(255,181,157,0.25)`,text:T.warning,label:"Em revisão"},
};
function CalendarScreen() {
  const [sel,setSel]=useState(6);
  const startDay=5; // Fri
  const cells=[];
  for(let i=0;i<startDay;i++) cells.push(null);
  for(let d=1;d<=31;d++) cells.push(d);
  while(cells.length%7!==0) cells.push(null);
  const selEvents=CAL_EVENTS[sel]||[];
  return(
    <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>
      <Topbar title="Calendário Editorial" sub="Techwave Solutions · Maio 2026">
        <div style={{display:"flex",alignItems:"center",gap:8,padding:"5px 12px",borderRadius:8,border:`1px solid ${T.border}`,background:`rgba(153,205,241,0.08)`,fontSize:12,fontWeight:500,color:T.success}}>
          <div style={{width:6,height:6,borderRadius:"50%",background:T.success}}/> 5 publicados
        </div>
        <div style={{display:"flex",alignItems:"center",gap:8,padding:"5px 12px",borderRadius:8,border:`1px solid ${T.border}`,background:`rgba(180,197,255,0.08)`,fontSize:12,fontWeight:500,color:T.primary}}>
          <div style={{width:6,height:6,borderRadius:"50%",background:T.pContainer}}/> 20 agendados
        </div>
        <Btn variant="secondary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>}>Filtrar</Btn>
        <Btn variant="primary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>}>Nova peça</Btn>
      </Topbar>
      <div style={{flex:1,display:"flex",overflow:"hidden"}}>
        {/* Grid */}
        <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>
          <div style={{display:"grid",gridTemplateColumns:"repeat(7,1fr)",borderBottom:`1px solid ${T.border}`,flexShrink:0}}>
            {["Dom","Seg","Ter","Qua","Qui","Sex","Sáb"].map(d=>(
              <div key={d} style={{padding:"10px 0",textAlign:"center",fontSize:11,fontWeight:700,color:T.muted,textTransform:"uppercase",letterSpacing:".07em",borderRight:`1px solid ${T.border}`}}>{d}</div>
            ))}
          </div>
          <div style={{flex:1,overflowY:"auto",display:"grid",gridTemplateColumns:"repeat(7,1fr)",gridAutoRows:"minmax(90px,1fr)",alignContent:"start"}}>
            {cells.map((d,i)=>{
              if(!d) return <div key={i} style={{background:`rgba(15,20,26,0.5)`,borderRight:`1px solid ${T.border}`,borderBottom:`1px solid ${T.border}`,minHeight:90}}/>;
              const evs=CAL_EVENTS[d]||[];
              const isSel=d===sel;
              const isToday=d===6;
              const isPast=d<6;
              return(
                <div key={i} onClick={()=>setSel(d)} style={{background:isSel?`rgba(0,82,220,0.08)`:isPast?`rgba(15,20,26,0.7)`:"transparent",borderRight:`1px solid ${T.border}`,borderBottom:`1px solid ${T.border}`,padding:"8px",cursor:"pointer",minHeight:90}}>
                  <div style={{width:26,height:26,borderRadius:6,display:"flex",alignItems:"center",justifyContent:"center",fontSize:12,fontWeight:isToday?700:isSel?600:400,background:isToday?T.pContainer:isSel?`rgba(0,82,220,0.3)`:"transparent",color:isToday?"#fff":isSel?T.primary:isPast?T.muted:T.txt,marginBottom:4}}>{d}</div>
                  <div style={{display:"flex",flexDirection:"column",gap:3}}>
                    {evs.slice(0,2).map((ev,ei)=>{
                      const s=CAL_STATUS[ev.status];
                      return(<div key={ei} style={{display:"flex",alignItems:"center",gap:4,padding:"2px 5px",borderRadius:4,background:s.bg,border:`1px solid ${s.bdr}`,overflow:"hidden"}}>
                        <div style={{width:4,height:4,borderRadius:"50%",background:s.dot,flexShrink:0}}/>
                        <span style={{fontSize:10,fontWeight:600,color:s.text,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap",flex:1}}>{ev.title}</span>
                      </div>);
                    })}
                    {evs.length>2&&<div style={{fontSize:10,color:T.muted,paddingLeft:4}}>+{evs.length-2} mais</div>}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
        {/* Right panel */}
        <div style={{width:260,flexShrink:0,borderLeft:`1px solid ${T.border}`,display:"flex",flexDirection:"column",background:"rgba(24,28,35,0.6)",backdropFilter:"blur(16px)"}}>
          <div style={{padding:"16px",borderBottom:`1px solid ${T.border}`}}>
            <div style={{fontSize:13,fontWeight:600,color:T.txt,marginBottom:12}}>Maio 2026</div>
            <div style={{display:"grid",gridTemplateColumns:"repeat(7,1fr)",marginBottom:6}}>
              {["D","S","T","Q","Q","S","S"].map((d,i)=>(<div key={i} style={{textAlign:"center",fontSize:10,fontWeight:700,color:T.muted,padding:"3px 0"}}>{d}</div>))}
            </div>
            <div style={{display:"grid",gridTemplateColumns:"repeat(7,1fr)",gap:1}}>
              {cells.map((d,i)=>{
                if(!d) return <div key={i}/>;
                const isSel=d===sel;const isToday=d===6;
                return(<div key={i} onClick={()=>setSel(d)} style={{aspectRatio:"1",display:"flex",alignItems:"center",justifyContent:"center",borderRadius:4,cursor:"pointer",fontSize:11,fontWeight:isSel||isToday?700:400,background:isSel?T.pContainer:isToday?`rgba(0,82,220,0.2)`:"transparent",color:isSel?"#fff":isToday?T.primary:T.muted,position:"relative"}}>
                  {d}
                  {CAL_EVENTS[d]&&!isSel&&<div style={{position:"absolute",bottom:2,left:"50%",transform:"translateX(-50%)",width:3,height:3,borderRadius:"50%",background:T.primary}}/>}
                </div>);
              })}
            </div>
          </div>
          <div style={{flex:1,overflowY:"auto",padding:"14px 14px 8px"}}>
            <div style={{fontSize:12,fontWeight:600,color:T.txt,marginBottom:3}}>{sel} de Maio · {["Dom","Seg","Ter","Qua","Qui","Sex","Sáb"][(sel-1+5)%7]}</div>
            <div style={{fontSize:11,color:T.muted,marginBottom:12}}>{selEvents.length} {selEvents.length===1?"peça":"peças"}</div>
            {selEvents.length===0?(
              <div style={{textAlign:"center",padding:"20px 0",color:T.muted,fontSize:12}}>Nenhuma peça neste dia</div>
            ):(
              <div style={{display:"flex",flexDirection:"column",gap:7}}>
                {selEvents.map((ev,i)=>{
                  const s=CAL_STATUS[ev.status];
                  return(<div key={i} style={{background:T.hover,border:`1px solid ${T.border}`,borderLeft:`2px solid ${s.dot}`,borderRadius:8,padding:"9px 10px",cursor:"pointer"}}>
                    <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:5}}>
                      <ChIcon ch={ev.ch} size={16}/>
                      <Badge variant={ev.status==="published"?"published":ev.status==="scheduled"?"scheduled":ev.status==="approved"?"approved":"generating"} size="sm">{s.label}</Badge>
                    </div>
                    <div style={{fontSize:12,fontWeight:500,color:T.txt,lineHeight:"17px"}}>{ev.title}</div>
                    <div style={{fontSize:11,color:T.muted,marginTop:3}}>{ev.type}</div>
                  </div>);
                })}
              </div>
            )}
            <div style={{marginTop:12}}>
              <Btn variant="secondary" style={{width:"100%",justifyContent:"center",fontSize:12}} icon={<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>}>
                Adicionar peça
              </Btn>
            </div>
          </div>
          <div style={{padding:"12px 14px",borderTop:`1px solid ${T.border}`}}>
            <div style={{fontSize:10,fontWeight:700,color:T.muted,textTransform:"uppercase",letterSpacing:".07em",marginBottom:8}}>Legenda</div>
            {Object.entries(CAL_STATUS).map(([k,v])=>(<div key={k} style={{display:"flex",alignItems:"center",gap:7,marginBottom:5}}><div style={{width:7,height:7,borderRadius:2,background:v.dot}}/><span style={{fontSize:11,color:T.txt2}}>{v.label}</span></div>))}
          </div>
        </div>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════════════
   SCREEN 3 — PIPELINE
═══════════════════════════════════════════════════════════════════════ */
const PIPE_COLS = [
  { id:"generating", label:"Gerando",            dot:T.warning,  count:3, skeletons:["Gerando copy…","Criando visual…","Analisando pauta…"] },
  { id:"review",     label:"Pronto para revisão", dot:T.primary,  count:4, cards:[
    {ch:"instagram",type:"Carrossel",bv:94,meta:"Entregue há 2h",copy:"5 tendências de tecnologia para ficar de olho em 2026 — de IA generativa a computação quântica acessível.",actions:["view","approve","reject"]},
    {ch:"linkedin", type:"Post",     bv:81,meta:"52h aguardando",copy:"Como a automação inteligente está redefinindo o papel dos times de TI — reflexão sobre o futuro do trabalho.",late:true,actions:["view","approve","reject"]},
    {ch:"email",    type:"Newsletter",bv:91,meta:"Entregue há 5h",copy:"Cases de sucesso em transformação digital no setor industrial e oportunidades de crescimento para 2026.",actions:["view","approve","reject"]},
    {ch:"instagram",type:"Story",    bv:88,meta:"Entregue há 1h",copy:"Bastidores do nosso time técnico: como construímos soluções sob medida para PMEs em crescimento.",actions:["view","approve","reject"]},
  ]},
  { id:"approved",   label:"Aprovado",            dot:"#4ade80",  count:3, cards:[
    {ch:"linkedin", type:"Artigo", bv:96,meta:"Aprovado por Marina R.",copy:"Cibersegurança proativa em empresas de médio porte: por que esperar o incidente já é tarde demais.",actions:["view","schedule"]},
    {ch:"instagram",type:"Post",   bv:89,meta:"Aprovado por você",     copy:"Cada linha de código é um tijolo de confiança. Conheça nossa metodologia ágil com SLAs de 99,9%.",actions:["view","schedule"]},
    {ch:"facebook", type:"Post",   bv:84,meta:"Aprovado há 3h",        copy:"70% dos problemas de TI em PMEs podem ser evitados com monitoramento preventivo. Confira nosso guia.",actions:["view","schedule"]},
  ]},
  { id:"scheduled",  label:"Agendado",            dot:"#c084fc",  count:2, cards:[
    {ch:"instagram",type:"Carrossel",bv:92,meta:"Amanhã · 09:30",schedColor:"#c084fc",copy:"7 passos para modernizar a infraestrutura de TI sem parar as operações."},
    {ch:"linkedin", type:"Post",     bv:87,meta:"07/05 · 11:00", schedColor:"#c084fc",copy:"Buscamos engenheiro(a) de DevOps sênior apaixonado(a) por automação e cultura ágil."},
  ]},
  { id:"published",  label:"Publicado",           dot:T.success,  count:2, cards:[
    {ch:"instagram",type:"Post",meta:"05/05 · 10:00",metric:"284 curtidas",copy:"Transformação digital não é sobre tecnologia — é sobre pessoas. Veja como nosso time faz a diferença."},
    {ch:"linkedin", type:"Artigo",meta:"04/05 · 09:00",metric:"1.2k views",copy:"Por que empresas B2B perdem clientes por falta de presença digital — e como reverter isso agora."},
  ]},
  { id:"failed",     label:"Falha",               dot:T.error,    count:1, cards:[
    {ch:"tiktok",type:"Vídeo",failed:true,meta:"05/05 · 14:00",copy:"Vídeo sobre tendências de cloud computing — falha na autenticação com a API do TikTok.",actions:["view","retry"]},
  ]},
];
function PipelineCard({card,colId}) {
  const bvV=!card.bv?null:card.bv>=90?"success":card.bv>=80?"warning":"error";
  return(
    <Card style={{padding:"12px",borderLeft:card.late||card.failed?`2px solid ${T.error}`:undefined,opacity:colId==="published"?0.72:1}}>
      <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:9}}>
        <div style={{display:"flex",alignItems:"center",gap:7}}><ChIcon ch={card.ch} size={20}/><span style={{fontSize:12,fontWeight:600,color:T.txt2}}>{CH[card.ch]?.label}</span></div>
        <Badge variant={card.failed?"error":"outline"} size="sm">{card.type}</Badge>
      </div>
      <p style={{fontSize:12.5,color:T.txt2,lineHeight:"19px",marginBottom:9,display:"-webkit-box",WebkitLineClamp:2,WebkitBoxOrient:"vertical",overflow:"hidden"}}>{card.copy}</p>
      <div style={{display:"flex",alignItems:"center",gap:6}}>
        {card.late&&<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke={T.error} strokeWidth="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>}
        <span style={{fontSize:11,color:card.late?T.error:card.schedColor?card.schedColor:T.muted,fontWeight:card.schedColor?600:400,flex:1}}>{card.meta}</span>
        {bvV&&<Badge variant={bvV} size="sm">BV {card.bv}</Badge>}
        {card.metric&&<span style={{fontSize:11,fontWeight:600,color:T.success}}>{card.metric}</span>}
      </div>
      {card.actions&&(
        <div style={{display:"flex",gap:5,marginTop:9,paddingTop:9,borderTop:`1px solid ${T.border}`}}>
          {card.actions.includes("view")&&<Btn variant="secondary" size="sm" style={{flex:1,fontSize:11,padding:"4px 8px"}}>Ver</Btn>}
          {card.actions.includes("approve")&&<Btn variant="success" size="sm" style={{flex:1,fontSize:11,padding:"4px 8px"}} icon={<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>}>Aprovar</Btn>}
          {card.actions.includes("reject")&&<Btn variant="danger" size="sm" style={{flex:0,padding:"4px 8px"}} icon={<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>}/>}
          {card.actions.includes("schedule")&&<Btn variant="purple" size="sm" style={{flex:1,fontSize:11,padding:"4px 8px"}} icon={<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>}>Agendar</Btn>}
          {card.actions.includes("retry")&&<Btn variant="danger" size="sm" style={{flex:1,fontSize:11,padding:"4px 8px"}} icon={<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 .49-3"/></svg>}>Tentar novamente</Btn>}
        </div>
      )}
    </Card>
  );
}
function PipelineScreen() {
  const [filter,setFilter]=useState("Todos");
  return(
    <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>
      <Topbar title="Pipeline" sub="Techwave Solutions · Maio 2026">
        <div style={{display:"flex",border:`1px solid ${T.border}`,borderRadius:8,overflow:"hidden"}}>
          {[<svg key="k" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="5" height="18" rx="1"/><rect x="10" y="6" width="5" height="12" rx="1"/><rect x="17" y="4" width="5" height="15" rx="1"/></svg>,<svg key="l" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/></svg>].map((ic,i)=>(
            <div key={i} style={{padding:"6px 10px",cursor:"pointer",display:"flex",alignItems:"center",background:i===0?T.hover:"transparent",color:i===0?T.txt:T.muted,borderLeft:i>0?`1px solid ${T.border}`:"none"}}>{ic}</div>
          ))}
        </div>
        <Btn variant="secondary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>}>Filtrar</Btn>
        <Btn variant="primary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>}>Nova peça</Btn>
      </Topbar>
      {/* Filter bar */}
      <div style={{height:46,display:"flex",alignItems:"center",gap:6,padding:"0 24px",background:"rgba(15,20,26,0.6)",borderBottom:`1px solid ${T.border}`,flexShrink:0,overflowX:"auto"}}>
        <div style={{display:"flex",alignItems:"center",gap:6,padding:"5px 10px",border:`1px solid ${T.border}`,borderRadius:8,background:"rgba(28,32,39,0.5)",minWidth:180}}>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <input placeholder="Buscar peça…" style={{border:"none",outline:"none",background:"transparent",fontSize:12,color:T.txt,width:140,fontFamily:"inherit"}}/>
        </div>
        <div style={{width:1,height:16,background:T.border}}/>
        {["Todos","Instagram","LinkedIn","E-mail"].map(f=>(
          <button key={f} onClick={()=>setFilter(f)} style={{padding:"4px 11px",borderRadius:8,fontSize:12,fontWeight:filter===f?700:500,border:`1px solid ${filter===f?`rgba(180,197,255,0.3)`:"transparent"}`,background:filter===f?`rgba(180,197,255,0.1)`:"transparent",color:filter===f?T.primary:T.muted,cursor:"pointer",fontFamily:"inherit"}}>{f}</button>
        ))}
        <div style={{width:1,height:16,background:T.border}}/>
        <span style={{display:"inline-flex",alignItems:"center",gap:5,padding:"3px 9px",borderRadius:99,border:`1px solid rgba(255,180,171,0.3)`,background:`rgba(255,180,171,0.08)`,color:T.error,fontSize:11,fontWeight:700,letterSpacing:".07em",textTransform:"uppercase"}}>
          <svg width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
          2 aguardando +48h
        </span>
      </div>
      {/* Board */}
      <div style={{flex:1,overflowX:"auto",overflowY:"hidden",padding:"16px 24px",display:"flex",gap:12,alignItems:"flex-start"}}>
        {PIPE_COLS.map(col=>(
          <div key={col.id} style={{width:256,flexShrink:0,display:"flex",flexDirection:"column"}}>
            <div style={{display:"flex",alignItems:"center",gap:8,padding:"0 2px 10px"}}>
              <div style={{width:6,height:6,borderRadius:"50%",background:col.dot}}/>
              <span style={{fontSize:12,fontWeight:700,color:T.txt,flex:1}}>{col.label}</span>
              <span style={{fontSize:11,fontWeight:600,color:T.muted,background:T.hover,border:`1px solid ${T.border}`,padding:"1px 7px",borderRadius:99}}>{col.count}</span>
            </div>
            <div style={{display:"flex",flexDirection:"column",gap:7,overflowY:"auto",paddingBottom:24,maxHeight:"calc(100vh - 180px)"}}>
              {col.skeletons
                ?col.skeletons.map((s,i)=>(
                  <Card key={i} style={{padding:"12px"}}>
                    <Skel w="50%" h={20} mb={10}/><Skel h={12}/><Skel w="70%" h={12} mb={10}/>
                    <div style={{display:"flex",alignItems:"center",gap:5}}>{[0,1,2].map(j=>(<div key={j} style={{width:4,height:4,borderRadius:"50%",background:T.warning,animation:`pulse 1s ${j*0.18}s ease-in-out infinite`}}/>))}<span style={{fontSize:11,color:T.muted}}>{s}</span></div>
                  </Card>
                ))
                :col.cards?.map((card,i)=><PipelineCard key={i} card={card} colId={col.id}/>)
              }
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════════════
   SCREEN 4 — BANCO DE IDEIAS
═══════════════════════════════════════════════════════════════════════ */
const SOURCE_CFG={
  crawler: {label:"Crawler",bg:`rgba(180,197,255,0.1)`,bdr:`rgba(180,197,255,0.25)`,text:T.primary},
  trending:{label:"Trending",bg:`rgba(255,180,171,0.1)`,bdr:`rgba(255,180,171,0.25)`,text:T.error},
  manual:  {label:"Manual",bg:`rgba(140,144,162,0.1)`,bdr:`rgba(140,144,162,0.2)`,text:T.muted},
};
const IDEA_STATUS_CFG={
  new:     {label:"Nova",bg:`rgba(180,197,255,0.1)`,bdr:`rgba(180,197,255,0.25)`,text:T.primary},
  briefed: {label:"Em brief",bg:`rgba(255,181,157,0.1)`,bdr:`rgba(255,181,157,0.25)`,text:T.warning},
  used:    {label:"Utilizada",bg:`rgba(153,205,241,0.1)`,bdr:`rgba(153,205,241,0.25)`,text:T.success},
};
const IDEAS_DATA=[
  {id:1,source:"crawler",status:"new",ch:"linkedin",type:"Artigo",title:"Como reduzir o tempo de resposta a incidentes com automação de TI",context:"O crawler identificou que concorrentes têm artigos sobre gestão de incidentes com alta performance. Oportunidade de posicionamento técnico diferenciado.",topics:["automação","SLA","DevOps"],score:92,added:"há 2 dias"},
  {id:2,source:"trending",status:"new",ch:"instagram",type:"Carrossel",title:"IA no setor industrial: o que muda para os times de TI em 2026",context:"Trending no LinkedIn Brasil e Google Trends. Volume de buscas aumentou 340% na última semana. Alta janela de oportunidade.",topics:["IA","indústria","2026"],score:96,added:"há 4h",hot:true},
  {id:3,source:"crawler",status:"new",ch:"email",type:"Newsletter",title:"Digest de segurança: as 5 vulnerabilidades mais exploradas em PMEs",context:"Identificado gap de conteúdo: concorrentes não abordam segurança com foco específico em PMEs. Alta relevância para o ICP da Techwave.",topics:["segurança","PME","vulnerabilidade"],score:88,added:"há 1 dia"},
  {id:4,source:"manual",status:"new",ch:"tiktok",type:"Vídeo",title:"O que é uptime de 99,9%? Explicado em 60 segundos",context:"Conteúdo educativo de topo de funil para aumentar alcance orgânico no TikTok.",topics:["uptime","SLA","educativo"],score:84,added:"há 3 dias"},
  {id:5,source:"trending",status:"new",ch:"multi",type:"Campanha",title:"Mês da Transformação Digital: série de conteúdos maio/junho",context:"Hashtag #TransformaçãoDigital em alta. Oportunidade para série cross-canal com narrativa de 4 semanas.",topics:["transformação","série","campanha"],score:94,added:"há 6h",hot:true},
  {id:6,source:"crawler",status:"briefed",ch:"linkedin",type:"Post",title:"Por que 60% das migrações para cloud falham — e como evitar",context:"Pauta enviada para brief em 02/05. Abordagem focada em erros comuns que a Techwave já resolveu para clientes.",topics:["cloud","migração","erros"],score:87,added:"há 1 sem"},
  {id:7,source:"manual",status:"briefed",ch:"instagram",type:"Reels",title:"Dia a dia de um engenheiro de infraestrutura na Techwave",context:"Conteúdo humanizado sobre cultura interna. Brief criado em 01/05.",topics:["cultura","equipe","bastidores"],score:82,added:"há 1 sem"},
  {id:8,source:"trending",status:"used",ch:"instagram",type:"Carrossel",title:"5 tendências de tecnologia para 2026",context:"Ideia utilizada. Publicado em 01/05 com 18.4k de alcance e engajamento de 9.2%.",topics:["tendências","tech","2026"],score:94,added:"há 2 sem"},
  {id:9,source:"manual",status:"new",ch:"facebook",type:"Post",title:"Case: cliente do setor logístico reduz downtime em 80%",context:"Case real com dados de impacto. Excelente para prova social no Facebook onde o público é mais decisor de negócio.",topics:["case","logística","monitoramento"],score:91,added:"há 2 dias"},
  {id:10,source:"trending",status:"new",ch:"tiktok",type:"Vídeo",title:"DevOps explicado para CEOs que não são técnicos",context:"Formato simplificado em alta no TikTok. Potencial de viralização com linguagem acessível.",topics:["DevOps","CEO","simplificado"],score:85,added:"há 8h",hot:true},
];
function IdeiaCard({idea,onBrief}) {
  const src=SOURCE_CFG[idea.source];
  const sts=IDEA_STATUS_CFG[idea.status];
  const bvV=idea.score>=90?"success":idea.score>=82?"warning":"error";
  const isUsed=idea.status==="used";
  return(
    <Card style={{padding:"13px 15px",borderLeft:idea.hot?`2px solid ${T.error}`:undefined,opacity:isUsed?0.6:1}}>
      <div style={{display:"flex",alignItems:"center",gap:6,flexWrap:"wrap",marginBottom:9}}>
        <ChIcon ch={idea.ch} size={18}/>
        <span style={{fontSize:11,fontWeight:600,color:T.txt2}}>{CH[idea.ch]?.label}</span>
        <span style={{fontSize:11,color:T.border}}>·</span>
        <span style={{display:"inline-flex",alignItems:"center",padding:"2px 7px",borderRadius:99,border:`1px solid ${src.bdr}`,background:src.bg,color:src.text,fontSize:10,fontWeight:700,textTransform:"uppercase",letterSpacing:".07em"}}>{src.label}</span>
        <span style={{display:"inline-flex",alignItems:"center",padding:"2px 7px",borderRadius:99,border:`1px solid ${sts.bdr}`,background:sts.bg,color:sts.text,fontSize:10,fontWeight:700,textTransform:"uppercase",letterSpacing:".07em"}}>{sts.label}</span>
        {idea.hot&&<span style={{display:"inline-flex",alignItems:"center",gap:3,padding:"2px 7px",borderRadius:99,border:`1px solid rgba(255,180,171,0.3)`,background:`rgba(255,180,171,0.08)`,color:T.error,fontSize:10,fontWeight:700,textTransform:"uppercase",letterSpacing:".07em"}}>Trending</span>}
        <span style={{marginLeft:"auto",fontSize:11,color:T.muted}}>{idea.added}</span>
      </div>
      <div style={{fontSize:13,fontWeight:700,color:T.txt,lineHeight:"20px",marginBottom:6}}>{idea.title}</div>
      <p style={{fontSize:12,color:T.muted,lineHeight:"18px",marginBottom:9,display:"-webkit-box",WebkitLineClamp:2,WebkitBoxOrient:"vertical",overflow:"hidden"}}>{idea.context}</p>
      <div style={{display:"flex",alignItems:"center",gap:6,flexWrap:"wrap"}}>
        {idea.topics.map(t=>(<span key={t} style={{fontSize:11,fontWeight:600,color:T.muted,background:`rgba(66,70,86,0.25)`,border:`1px solid ${T.border}`,padding:"2px 8px",borderRadius:99}}>#{t}</span>))}
        <span style={{fontSize:11,color:T.muted,marginLeft:4}}>{idea.type}</span>
        <span style={{marginLeft:"auto"}}><Badge variant={bvV} size="sm">BV {idea.score}</Badge></span>
      </div>
      {!isUsed&&(
        <div style={{display:"flex",gap:5,marginTop:10,paddingTop:10,borderTop:`1px solid ${T.border}`}}>
          {idea.status==="new"&&<Btn variant="primary" size="sm" style={{flex:1,fontSize:11,padding:"4px 8px"}} icon={<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>} onClick={()=>onBrief(idea.id)}>Criar brief</Btn>}
          {idea.status==="briefed"&&<Btn variant="success" size="sm" style={{flex:1,fontSize:11,padding:"4px 8px"}}>Ver no pipeline</Btn>}
          <Btn variant="ghost" size="sm" style={{fontSize:11,padding:"4px 10px",color:T.muted}}>Arquivar</Btn>
        </div>
      )}
    </Card>
  );
}
function IdeaisScreen() {
  const [statusFilter,setStatusFilter]=useState("all");
  const [sourceFilter,setSourceFilter]=useState("all");
  const [search,setSearch]=useState("");
  const [ideas,setIdeas]=useState(IDEAS_DATA);
  const handleBrief=id=>setIdeas(prev=>prev.map(i=>i.id===id?{...i,status:"briefed"}:i));
  const filtered=ideas.filter(i=>{
    if(statusFilter!=="all"&&i.status!==statusFilter)return false;
    if(sourceFilter!=="all"&&i.source!==sourceFilter)return false;
    if(search&&!i.title.toLowerCase().includes(search.toLowerCase()))return false;
    return true;
  });
  const tabs=[["all","Todas",ideas.length],["new","Novas",ideas.filter(i=>i.status==="new").length],["briefed","Em brief",ideas.filter(i=>i.status==="briefed").length],["used","Utilizadas",ideas.filter(i=>i.status==="used").length]];
  return(
    <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>
      <Topbar title="Banco de Ideias" sub={`Techwave Solutions · ${ideas.length} ideias catalogadas`}>
        <div style={{display:"flex",alignItems:"center",gap:7,padding:"5px 11px",borderRadius:8,border:`1px solid rgba(153,205,241,0.2)`,background:`rgba(153,205,241,0.07)`,fontSize:12,fontWeight:600,color:T.success}}>
          <div style={{width:6,height:6,borderRadius:"50%",background:T.success}}/>Crawler · há 2h
        </div>
        <div style={{display:"flex",alignItems:"center",gap:6,padding:"5px 11px",borderRadius:8,border:`1px solid rgba(255,180,171,0.25)`,background:`rgba(255,180,171,0.07)`,fontSize:12,fontWeight:600,color:T.error}}>
          <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
          3 trending agora
        </div>
        <Btn variant="secondary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>}>Executar crawler</Btn>
        <Btn variant="primary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>}>Adicionar ideia</Btn>
      </Topbar>
      {/* Filter bar */}
      <div style={{background:"rgba(15,20,26,0.6)",borderBottom:`1px solid ${T.border}`,flexShrink:0}}>
        <div style={{display:"flex",alignItems:"center",padding:"0 24px",borderBottom:`1px solid rgba(66,70,86,0.15)`}}>
          {tabs.map(([k,l,n])=>(
            <button key={k} onClick={()=>setStatusFilter(k)} style={{display:"flex",alignItems:"center",gap:6,padding:"11px 14px",background:"transparent",border:"none",borderBottom:statusFilter===k?`2px solid ${T.pContainer}`:"2px solid transparent",color:statusFilter===k?T.primary:T.muted,fontWeight:statusFilter===k?700:500,fontSize:13,cursor:"pointer",fontFamily:"inherit",marginBottom:-1}}>
              {l}<span style={{fontSize:10,fontWeight:700,padding:"1px 6px",borderRadius:99,background:statusFilter===k?`rgba(180,197,255,0.15)`:`rgba(66,70,86,0.3)`,color:statusFilter===k?T.primary:T.muted}}>{n}</span>
            </button>
          ))}
        </div>
        <div style={{display:"flex",alignItems:"center",gap:7,padding:"9px 24px",overflowX:"auto"}}>
          <div style={{display:"flex",alignItems:"center",gap:6,padding:"5px 10px",border:`1px solid ${T.border}`,borderRadius:8,background:"rgba(28,32,39,0.5)",minWidth:190}}>
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
            <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Buscar ideia ou tema…" style={{border:"none",outline:"none",background:"transparent",fontSize:12,color:T.txt,width:"100%",fontFamily:"inherit"}}/>
          </div>
          <div style={{width:1,height:16,background:T.border}}/>
          {[["all","Todas as fontes"],["crawler","Crawler"],["trending","Trending"],["manual","Manual"]].map(([k,l])=>(
            <button key={k} onClick={()=>setSourceFilter(k)} style={{padding:"4px 11px",borderRadius:8,fontSize:12,fontWeight:sourceFilter===k?700:500,border:`1px solid ${sourceFilter===k?`rgba(180,197,255,0.3)`:"transparent"}`,background:sourceFilter===k?`rgba(180,197,255,0.1)`:"transparent",color:sourceFilter===k?T.primary:T.muted,cursor:"pointer",fontFamily:"inherit"}}>{l}</button>
          ))}
        </div>
      </div>
      <div style={{flex:1,overflowY:"auto",padding:"18px 24px"}}>
        {filtered.length===0?(
          <div style={{display:"flex",flexDirection:"column",alignItems:"center",justifyContent:"center",height:"60%",gap:10,color:T.muted}}>
            <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.4"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
            <div style={{fontSize:14,fontWeight:600,color:T.txt2}}>Nenhuma ideia encontrada</div>
            <div style={{fontSize:13}}>Ajuste os filtros ou adicione uma nova ideia</div>
          </div>
        ):(
          <div style={{columns:"2 auto",columnGap:14,columnFill:"balance"}}>
            {filtered.map(idea=>(<div key={idea.id} style={{breakInside:"avoid",marginBottom:14}}><IdeiaCard idea={idea} onBrief={handleBrief}/></div>))}
          </div>
        )}
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════════════
   SCREEN 5 — BRIEFS
═══════════════════════════════════════════════════════════════════════ */
const BRIEF_STATUS={
  draft:     {label:"Rascunho",  bg:`rgba(140,144,162,0.1)`,bdr:`rgba(140,144,162,0.2)`,text:T.muted},
  review:    {label:"Em revisão",bg:`rgba(255,181,157,0.1)`,bdr:`rgba(255,181,157,0.25)`,text:T.warning},
  approved:  {label:"Aprovado", bg:`rgba(153,205,241,0.1)`,bdr:`rgba(153,205,241,0.25)`,text:T.success},
  generating:{label:"Gerando",  bg:`rgba(180,197,255,0.1)`,bdr:`rgba(180,197,255,0.25)`,text:T.primary},
};
const BRIEFS_DATA=[
  {id:1,title:"Como reduzir o tempo de resposta a incidentes com automação",ch:"linkedin",type:"Artigo",status:"review",created:"05/05/2026",updated:"há 1h",
   objective:"Posicionar a Techwave como referência técnica em automação de resposta a incidentes, gerando leads qualificados no segmento enterprise.",
   audience:"CTOs e gerentes de TI de empresas com 100–500 funcionários que ainda lidam com processos manuais de resposta.",
   keyMessages:["Incidentes manuais custam em média 3,4h a mais por evento","Automação reduz MTTR em até 70% sem aumentar headcount","Techwave já implementou isso em 12 clientes no último ano"],
   tone:"Técnico e consultivo. Usar dados reais e cases. Tom de parceiro estratégico, não de vendedor.",
   format:"1.200–1.500 palavras. Estrutura: problema → custo → solução → case → CTA. Mínimo 2 dados quantitativos.",
   cta:"Baixar nosso template gratuito de runbook de resposta a incidentes",
   keywords:["automação TI","MTTR","resposta a incidentes","ITOps","DevOps"],
   references:["Post do Gartner sobre automação ITOps Q1 2026","Case interno: cliente logística — redução de 80% no downtime"],
   visualRef:"Paleta clean, gráfico de comparação MTTR antes/depois. Sem imagens de stock. Ícones lineares.",
   notes:"Evitar mencionar concorrentes pelo nome. Não prometer ROI específico sem validação jurídica."},
  {id:2,title:"IA no setor industrial: o que muda para os times de TI em 2026",ch:"instagram",type:"Carrossel",status:"approved",created:"04/05/2026",updated:"há 5h",
   objective:"Aproveitar o pico de interesse em IA industrial para aumentar alcance orgânico e seguidores qualificados no Instagram.",
   audience:"Profissionais de TI e decisores de médias empresas industriais. Seguem conteúdo técnico mas preferem linguagem visual.",
   keyMessages:["IA generativa está chegando ao chão de fábrica","Times de TI precisarão integrar OT e IT de forma inédita","A Techwave já está preparando clientes para essa transição"],
   tone:"Direto, moderno, levemente provocador. Linguagem acessível mas com autoridade técnica.",
   format:"8–10 slides. Slide 1: gancho forte. Slides 2–7: um insight por slide. Slide 8: síntese. CTA + branding.",
   cta:"Salve para compartilhar com seu time · Fale com um especialista",
   keywords:["IA industrial","Industry 4.0","OT IT convergência","automação fabril"],
   references:["Relatório McKinsey: Manufacturing AI 2025","Artigo MIT sobre convergência OT/IT"],
   visualRef:"Estética tech-industrial. Tons escuros com destaque em verde néon ou azul elétrico. Tipografia bold.",
   notes:"Primeiro slide precisa parar o scroll. Testar variação com headline-pergunta vs headline-afirmação."},
  {id:3,title:"Digest de segurança: as 5 vulnerabilidades mais exploradas em PMEs",ch:"email",type:"Newsletter",status:"draft",created:"03/05/2026",updated:"há 2 dias",
   objective:"Nutrir a base de leads com conteúdo de valor sobre cibersegurança, reforçando a especialidade da Techwave.",
   audience:"Base de leads já cadastrados. Mix de decisores (C-level) e influenciadores (gerentes de TI). Abrem e-mails pela manhã.",
   keyMessages:["PMEs são alvo de 43% dos ataques cibernéticos globais","Phishing continua sendo o vetor #1 de entrada","Prevenção custa 10x menos que remediação"],
   tone:"Informativo e urgente sem alarmismo. Newsletter: saudação pessoal, destaque da semana, dica prática.",
   format:"600–800 palavras. Subject line testável (A/B). Preview text com gancho. CTA único e visível.",
   cta:"Agende uma auditoria gratuita de segurança",
   keywords:["cibersegurança PME","phishing","vulnerabilidade","LGPD","proteção de dados"],
   references:["Relatório Verizon DBIR 2025","CVEs críticos de abril/2026 — fonte NVD"],
   visualRef:"Layout de e-mail limpo, uma coluna, fundo branco. Header com logo. Botão CTA em #002CF3.",
   notes:"Incluir seção fixa 'Dica rápida da semana'. Personalizar saudação com primeiro nome."},
];
function BriefsScreen() {
  const [selId,setSelId]=useState(1);
  const [tab,setTab]=useState("brief");
  const [search,setSearch]=useState("");
  const brief=BRIEFS_DATA.find(b=>b.id===selId);
  const filtered=BRIEFS_DATA.filter(b=>b.title.toLowerCase().includes(search.toLowerCase()));
  const Sec=({label,children})=><div style={{marginBottom:18}}><div style={{fontSize:10,fontWeight:700,color:T.muted,textTransform:"uppercase",letterSpacing:".08em",marginBottom:7}}>{label}</div>{children}</div>;
  const InfoBox=({children,variant="default"})=>{
    const bg=variant==="primary"?`rgba(180,197,255,0.06)`:variant==="warning"?`rgba(255,181,157,0.06)`:T.hover;
    const bdr=variant==="primary"?`rgba(180,197,255,0.2)`:variant==="warning"?`rgba(255,181,157,0.2)`:T.border;
    return <div style={{fontSize:13,color:T.txt2,lineHeight:"20px",background:bg,border:`1px solid ${bdr}`,borderRadius:8,padding:"11px 13px"}}>{children}</div>;
  };
  return(
    <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>
      <Topbar title="Briefs" sub={`Techwave Solutions · ${BRIEFS_DATA.length} briefs ativos`}>
        <Btn variant="secondary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>}>Filtrar</Btn>
        <Btn variant="primary" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>}>Novo brief</Btn>
      </Topbar>
      <div style={{flex:1,display:"flex",overflow:"hidden"}}>
        {/* List */}
        <div style={{width:300,flexShrink:0,borderRight:`1px solid ${T.border}`,display:"flex",flexDirection:"column",background:"rgba(24,28,35,0.5)"}}>
          <div style={{padding:"14px 14px 10px",borderBottom:`1px solid ${T.border}`}}>
            <div style={{fontSize:13,fontWeight:600,color:T.txt,marginBottom:9}}>Todos <span style={{color:T.muted,fontWeight:400}}>({BRIEFS_DATA.length})</span></div>
            <div style={{display:"flex",alignItems:"center",gap:6,padding:"6px 10px",border:`1px solid ${T.border}`,borderRadius:8,background:"rgba(28,32,39,0.6)"}}>
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
              <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Buscar brief…" style={{border:"none",outline:"none",background:"transparent",fontSize:12,color:T.txt,width:"100%",fontFamily:"inherit"}}/>
            </div>
          </div>
          <div style={{flex:1,overflowY:"auto"}}>
            {filtered.map(b=>{
              const s=BRIEF_STATUS[b.status];
              const isSel=b.id===selId;
              return(<div key={b.id} onClick={()=>{setSelId(b.id);setTab("brief");}} style={{padding:"13px 14px",borderBottom:`1px solid rgba(66,70,86,0.15)`,cursor:"pointer",background:isSel?`rgba(180,197,255,0.05)`:"transparent",borderLeft:isSel?`2px solid ${T.pContainer}`:"2px solid transparent"}}>
                <div style={{display:"flex",alignItems:"center",gap:6,marginBottom:6}}><ChIcon ch={b.ch} size={17}/><span style={{fontSize:11,fontWeight:600,color:T.muted,flex:1}}>{b.type}</span><span style={{display:"inline-flex",alignItems:"center",padding:"2px 7px",borderRadius:99,border:`1px solid ${s.bdr}`,background:s.bg,color:s.text,fontSize:10,fontWeight:700,textTransform:"uppercase",letterSpacing:".07em"}}>{s.label}</span></div>
                <div style={{fontSize:12.5,fontWeight:600,color:isSel?T.primary:T.txt,lineHeight:"18px",marginBottom:4,display:"-webkit-box",WebkitLineClamp:2,WebkitBoxOrient:"vertical",overflow:"hidden"}}>{b.title}</div>
                <div style={{fontSize:10,color:T.muted}}>Atualizado {b.updated}</div>
              </div>);
            })}
          </div>
          <div style={{padding:"11px 14px",borderTop:`1px solid ${T.border}`}}>
            <Btn variant="secondary" style={{width:"100%",justifyContent:"center",fontSize:12}} icon={<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>}>Novo brief</Btn>
          </div>
        </div>
        {/* Detail */}
        {brief&&(
          <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>
            <div style={{padding:"18px 22px 0",borderBottom:`1px solid ${T.border}`,flexShrink:0,background:"rgba(15,20,26,0.4)"}}>
              <div style={{display:"flex",alignItems:"flex-start",justifyContent:"space-between",marginBottom:12}}>
                <div style={{flex:1,minWidth:0}}>
                  <div style={{display:"flex",alignItems:"center",gap:8,marginBottom:6}}><ChIcon ch={brief.ch} size={20}/><span style={{fontSize:12,fontWeight:600,color:T.muted}}>{CH[brief.ch]?.label}</span><span style={{color:T.border}}>·</span><span style={{fontSize:12,color:T.muted}}>{brief.type}</span><span style={{display:"inline-flex",alignItems:"center",padding:"2px 8px",borderRadius:99,border:`1px solid ${BRIEF_STATUS[brief.status].bdr}`,background:BRIEF_STATUS[brief.status].bg,color:BRIEF_STATUS[brief.status].text,fontSize:10,fontWeight:700,textTransform:"uppercase",letterSpacing:".07em"}}>{BRIEF_STATUS[brief.status].label}</span></div>
                  <h2 style={{fontSize:15,fontWeight:700,color:T.txt,lineHeight:"22px",marginBottom:3}}>{brief.title}</h2>
                  <span style={{fontSize:11,color:T.muted}}>Criado em {brief.created} · Atualizado {brief.updated}</span>
                </div>
                <div style={{display:"flex",gap:6,flexShrink:0,marginLeft:16}}>
                  <Btn variant="secondary" size="sm" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>}>Editar</Btn>
                  {brief.status!=="generating"&&<Btn variant="primary" size="sm" icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="5 3 19 12 5 21 5 3"/></svg>}>Gerar conteúdo</Btn>}
                </div>
              </div>
              <div style={{display:"flex",gap:0}}>
                {[["brief","Brief"],["gerado","Conteúdo gerado"],["historico","Histórico"]].map(([k,l])=>(
                  <button key={k} onClick={()=>setTab(k)} style={{padding:"9px 15px",background:"transparent",border:"none",borderBottom:tab===k?`2px solid ${T.pContainer}`:"2px solid transparent",color:tab===k?T.primary:T.muted,fontWeight:tab===k?700:500,fontSize:13,cursor:"pointer",fontFamily:"inherit",marginBottom:-1}}>{l}</button>
                ))}
              </div>
            </div>
            <div style={{flex:1,overflowY:"auto",padding:"18px 22px"}}>
              {tab==="brief"&&(
                <div style={{display:"flex",flexDirection:"column",maxWidth:680}}>
                  <Sec label="Objetivo"><InfoBox>{brief.objective}</InfoBox></Sec>
                  <Sec label="Público-alvo"><InfoBox>{brief.audience}</InfoBox></Sec>
                  <Sec label="Mensagens-chave">
                    <div style={{display:"flex",flexDirection:"column",gap:6}}>
                      {brief.keyMessages.map((m,i)=>(
                        <div key={i} style={{display:"flex",alignItems:"flex-start",gap:10,background:T.hover,border:`1px solid ${T.border}`,borderRadius:8,padding:"9px 12px"}}>
                          <div style={{width:18,height:18,borderRadius:"50%",background:`rgba(180,197,255,0.15)`,color:T.primary,fontSize:10,fontWeight:700,display:"flex",alignItems:"center",justifyContent:"center",flexShrink:0,marginTop:1}}>{i+1}</div>
                          <span style={{fontSize:13,color:T.txt2,lineHeight:"20px"}}>{m}</span>
                        </div>
                      ))}
                    </div>
                  </Sec>
                  <div style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:12,marginBottom:18}}>
                    <div><div style={{fontSize:10,fontWeight:700,color:T.muted,textTransform:"uppercase",letterSpacing:".08em",marginBottom:7}}>Tom & Voz</div><InfoBox>{brief.tone}</InfoBox></div>
                    <div><div style={{fontSize:10,fontWeight:700,color:T.muted,textTransform:"uppercase",letterSpacing:".08em",marginBottom:7}}>Formato</div><InfoBox>{brief.format}</InfoBox></div>
                  </div>
                  <Sec label="CTA Principal">
                    <div style={{display:"flex",alignItems:"center",gap:10,background:`rgba(0,82,220,0.08)`,border:`1px solid rgba(0,82,220,0.2)`,borderRadius:8,padding:"11px 13px"}}>
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke={T.primary} strokeWidth="2"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                      <span style={{fontSize:13,fontWeight:600,color:T.primary}}>{brief.cta}</span>
                    </div>
                  </Sec>
                  <div style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:12,marginBottom:18}}>
                    <div>
                      <div style={{fontSize:10,fontWeight:700,color:T.muted,textTransform:"uppercase",letterSpacing:".08em",marginBottom:7}}>Referências</div>
                      {brief.references.map((r,i)=>(<div key={i} style={{display:"flex",alignItems:"flex-start",gap:7,fontSize:12,color:T.muted,background:T.hover,border:`1px solid ${T.border}`,borderRadius:6,padding:"7px 10px",marginBottom:5}}><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="2" style={{flexShrink:0,marginTop:1}}><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>{r}</div>))}
                    </div>
                    <div><div style={{fontSize:10,fontWeight:700,color:T.muted,textTransform:"uppercase",letterSpacing:".08em",marginBottom:7}}>Referência Visual</div><InfoBox>{brief.visualRef}</InfoBox></div>
                  </div>
                  <Sec label="Palavras-chave">
                    <div style={{display:"flex",flexWrap:"wrap",gap:6}}>
                      {brief.keywords.map(k=>(<span key={k} style={{fontSize:11,fontWeight:600,color:T.muted,background:`rgba(66,70,86,0.25)`,border:`1px solid ${T.border}`,padding:"3px 10px",borderRadius:99}}>#{k}</span>))}
                    </div>
                  </Sec>
                  {brief.notes&&<Sec label="Observações"><div style={{display:"flex",alignItems:"flex-start",gap:9,background:`rgba(255,181,157,0.06)`,border:`1px solid rgba(255,181,157,0.2)`,borderRadius:8,padding:"11px 13px"}}><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke={T.warning} strokeWidth="2" style={{flexShrink:0,marginTop:1}}><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg><span style={{fontSize:13,color:T.warning,lineHeight:"20px"}}>{brief.notes}</span></div></Sec>}
                </div>
              )}
              {tab==="gerado"&&(
                <div style={{display:"flex",flexDirection:"column",alignItems:"center",justifyContent:"center",height:"60%",gap:12,textAlign:"center"}}>
                  <div style={{width:48,height:48,borderRadius:12,background:T.hover,border:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"center"}}><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="1.7"><polygon points="5 3 19 12 5 21 5 3"/></svg></div>
                  <div style={{fontSize:14,fontWeight:700,color:T.txt2}}>Conteúdo ainda não gerado</div>
                  <div style={{fontSize:13,color:T.muted,maxWidth:260}}>Clique em "Gerar conteúdo" para iniciar a produção com base neste brief.</div>
                  <Btn variant="primary" style={{marginTop:4}} icon={<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="5 3 19 12 5 21 5 3"/></svg>}>Gerar agora</Btn>
                </div>
              )}
              {tab==="historico"&&(
                <div style={{display:"flex",flexDirection:"column",maxWidth:600}}>
                  {[
                    {action:"Brief criado a partir da ideia do Banco de Ideias",who:"Higor",time:"05/05 · 14:32",icon:"create"},
                    {action:"Seção de mensagens-chave atualizada",who:"Higor",time:"05/05 · 15:10",icon:"edit"},
                    {action:"Brief enviado para revisão",who:"Higor",time:"05/05 · 16:04",icon:"review"},
                    {action:"Comentário: revisar tom da seção de CTA",who:"Marina R.",time:"05/05 · 17:22",icon:"comment"},
                  ].map((h,i)=>{
                    const ic={
                      create:<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.success} strokeWidth="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>,
                      edit:  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.primary} strokeWidth="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>,
                      review:<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.warning} strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>,
                      comment:<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke={T.muted} strokeWidth="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>,
                    }[h.icon];
                    return(<div key={i} style={{display:"flex",alignItems:"flex-start",gap:11,padding:"11px 0",borderBottom:`1px solid rgba(66,70,86,0.15)`}}>
                      <div style={{width:30,height:30,borderRadius:8,background:T.hover,border:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"center",flexShrink:0}}>{ic}</div>
                      <div style={{flex:1}}><div style={{fontSize:13,color:T.txt}}>{h.action}</div><div style={{fontSize:11,color:T.muted,marginTop:2}}>{h.who} · {h.time}</div></div>
                    </div>);
                  })}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════════════
   ROOT APP
═══════════════════════════════════════════════════════════════════════ */
export default function App() {
  const [screen, setScreen] = useState("dashboard");
  const screens = {
    dashboard: <DashboardScreen/>,
    calendar:  <CalendarScreen/>,
    pipeline:  <PipelineScreen/>,
    ideias:    <IdeaisScreen/>,
    briefs:    <BriefsScreen/>,
  };
  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
        @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.35} }
        ::-webkit-scrollbar { width: 4px; height: 4px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: rgba(66,70,86,0.6); border-radius: 4px; }
        button, input { font-family: 'Inter', sans-serif; }
      `}</style>
      <div style={{ display:"flex", height:"100vh", fontFamily:"'Inter',sans-serif", background:T.bg, overflow:"hidden", color:T.txt }}>
        <Sidebar active={screen} onNav={setScreen}/>
        <div style={{ flex:1, display:"flex", flexDirection:"column", overflow:"hidden", minWidth:0 }}>
          {screens[screen]}
        </div>
      </div>
    </>
  );
}
