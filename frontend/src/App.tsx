import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import * as api from "./api";

type Pantalla = "cargar" | "resultado" | "tablero" | "reportes" | "usuarios";
type Kpi = { total: number; validos: number; rechazados: number; pct_validos: number; tasa_errores: number; completitud: number };
type Hallazgo = { numero_fila: number; codigo: string; campo: string; valor_original: string; severidad: string; mensaje: string };
const NOMBRES: Record<Pantalla, string> = { cargar: "Cargar archivo", resultado: "Resultado de validación", tablero: "Tablero de control", reportes: "Reportes históricos", usuarios: "Usuarios (admin)" };

function Tarjeta({ t, v, c }: { t: string; v: string | number; c: string }) { return <div className={`tarjeta ${c}`}><small>{t}</small><b>{v}</b></div>; }

export default function App() {
  const [sesion, setSesion] = useState<{ nombre: string; rol: string } | null>(null);
  const [pantalla, setPantalla] = useState<Pantalla>("cargar");
  const [msg, setMsg] = useState<{ tipo: "error" | "ok"; texto: string } | null>(null);
  const [cargando, setCargando] = useState(false);
  const [kpi, setKpi] = useState<Kpi | null>(null);
  const [hallazgos, setHallazgos] = useState<Hallazgo[]>([]);
  const [totalHallazgos, setTotalHallazgos] = useState(0);
  const [confirmada, setConfirmada] = useState(false);
  const [panel, setPanel] = useState<any>(null);
  const [rep, setRep] = useState<any>(null);
  const [usuarios, setUsuarios] = useState<any[]>([]);
  const aviso = (tipo: "error" | "ok", texto: string) => setMsg({ tipo, texto });
  const intentar = async (f: () => Promise<void>) => { setCargando(true); setMsg(null); try { await f(); } catch (e: any) { aviso("error", e.message); } finally { setCargando(false); } };

  if (!sesion) return (
    <form className="login" onSubmit={e => { e.preventDefault(); const f = new FormData(e.currentTarget);
      intentar(async () => { const r = await api.login(String(f.get("email")), String(f.get("password"))); api.setToken(r.token); setSesion({ nombre: r.nombre, rol: r.rol }); }); }}>
      <h2>Iniciar sesión</h2><input name="email" type="email" placeholder="Correo" required /><input name="password" type="password" placeholder="Contraseña" required />
      <button className="principal" disabled={cargando}>Entrar</button>{msg && <div className="error" role="alert">{msg.texto}</div>}
    </form>);

  const ir = (p: Pantalla) => {
    setPantalla(p); setMsg(null);
    if (p === "tablero") intentar(async () => setPanel(await api.tablero()));
    if (p === "usuarios") intentar(async () => setUsuarios(await api.usuarios()));
  };
  const cargar = (file?: File) => file && intentar(async () => {
    const r = await api.validarArchivo(file); setKpi(r.kpi); setHallazgos(r.hallazgos); setTotalHallazgos(r.total_hallazgos); setConfirmada(false); setPantalla("resultado");
  });
  const menu = (Object.keys(NOMBRES) as Pantalla[]).filter(p => p !== "usuarios" || sesion.rol === "administrador");

  return (<>
    <header><h1>Calidad de datos · Ferretería Tornicomple</h1><span>{sesion.nombre} ({sesion.rol}) <button className="secundario" onClick={() => { api.setToken(""); setSesion(null); }}>Salir</button></span></header>
    <div className="layout"><nav>{menu.map(p => <button key={p} className={p === pantalla ? "activo" : ""} onClick={() => ir(p)}>{NOMBRES[p]}</button>)}</nav>
      <main>{msg && <div className={msg.tipo} role="alert">{msg.texto}</div>}
        {pantalla === "cargar" && <section><h2>Cargar archivo de ventas</h2><div className="zona"><p>Seleccione un archivo .xlsx o .csv (máximo 10 MB)</p>
          <input type="file" accept=".xlsx,.csv" disabled={cargando} onChange={e => cargar(e.target.files?.[0])} />{cargando && <p>Procesando…</p>}</div>
          <p>Reglas aplicadas: formato de fecha, duplicados, campos vacíos, valores atípicos y cantidades o precios no positivos.</p></section>}
        {pantalla === "resultado" && (kpi ? <section><h2>Resultado de la validación</h2>
          <div className="tarjetas"><Tarjeta t="Total de registros" v={kpi.total} c="azul" /><Tarjeta t="Válidos" v={`${kpi.validos} (${kpi.pct_validos} %)`} c="verde" />
            <Tarjeta t="Rechazados" v={`${kpi.rechazados} (${kpi.tasa_errores} %)`} c="rojo" /><Tarjeta t="Completitud" v={`${kpi.completitud} %`} c="amarillo" /></div>
          <h3>Hallazgos ({totalHallazgos}{totalHallazgos > hallazgos.length ? `, se muestran ${hallazgos.length}` : ""})</h3>
          <table><thead><tr><th>Fila</th><th>Regla</th><th>Campo</th><th>Valor original</th><th>Severidad</th><th>Mensaje</th></tr></thead>
            <tbody>{hallazgos.map((h, i) => <tr key={i}><td>{h.numero_fila}</td><td>{h.codigo}</td><td>{h.campo}</td><td>{h.valor_original}</td><td>{h.severidad}</td><td>{h.mensaje}</td></tr>)}</tbody></table>
          <div className="fila"><button className="principal" disabled={cargando || confirmada} onClick={() => intentar(async () => { const r = await api.confirmar(); setConfirmada(true); aviso("ok", `Carga ${r.id_carga} guardada: ${r.registros_guardados} registros válidos.`); })}>Confirmar y guardar registros válidos</button>
            <button className="secundario" onClick={() => setPantalla("cargar")}>Cargar otro archivo</button></div>
          <small>Solo se guardan los registros sin errores; las alertas (valores atípicos) no impiden guardar.</small></section> : <p>Aún no hay una validación. Cargue un archivo primero.</p>)}
        {pantalla === "tablero" && (panel?.ultima ? <section><h2>Tablero de control</h2><p>Última carga: {panel.ultima.nombre_archivo} (carga {panel.ultima.id_carga})</p>
          <div className="tarjetas"><Tarjeta t="% de registros válidos" v={`${panel.ultima.pct_validos} %`} c="verde" /><Tarjeta t="Tasa de errores" v={`${panel.ultima.tasa_errores} %`} c="amarillo" /><Tarjeta t="Completitud" v={`${panel.ultima.completitud} %`} c="azul" /></div>
          <div style={{ display: "flex", gap: 24, flexWrap: "wrap" }}>
            <div style={{ width: 420, height: 260 }}><h3>Hallazgos por dimensión ISO/IEC 25012</h3><ResponsiveContainer><BarChart data={panel.por_dimension}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="dimension" /><YAxis allowDecimals={false} /><Tooltip /><Bar dataKey="hallazgos" fill="#6fa8dc" /></BarChart></ResponsiveContainer></div>
            <div style={{ width: 420, height: 260 }}><h3>% de válidos por carga</h3><ResponsiveContainer><LineChart data={panel.serie}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="id_carga" /><YAxis domain={[0, 100]} /><Tooltip /><Line dataKey="pct_validos" stroke="#3f7fbf" /></LineChart></ResponsiveContainer></div></div></section>
          : <p>No hay cargas guardadas todavía.</p>)}
        {pantalla === "reportes" && <section><h2>Reportes históricos</h2><form className="fila" onSubmit={e => { e.preventDefault(); const f = new FormData(e.currentTarget); intentar(async () => setRep(await api.historial(String(f.get("d")), String(f.get("h"))))); }}>
          Desde <input type="date" name="d" required defaultValue="2026-01-01" /> Hasta <input type="date" name="h" required defaultValue="2026-12-31" /><button className="principal">Consultar</button></form>
          {rep && <><div className="tarjetas"><Tarjeta t="Cargas" v={rep.promedio.cargas} c="azul" /><Tarjeta t="% válidos (promedio)" v={`${rep.promedio.pct_validos} %`} c="verde" /><Tarjeta t="Tasa de errores" v={`${rep.promedio.tasa_errores} %`} c="amarillo" /><Tarjeta t="Completitud" v={`${rep.promedio.completitud} %`} c="azul" /></div>
            <table><thead><tr><th>Carga</th><th>Fecha</th><th>Archivo</th><th>% válidos</th><th>% errores</th><th>Completitud</th></tr></thead><tbody>{rep.cargas.map((c: any) => <tr key={c.id_carga}><td>{c.id_carga}</td><td>{String(c.fecha_carga).slice(0, 10)}</td><td>{c.nombre_archivo}</td><td>{c.pct_validos}</td><td>{c.tasa_errores}</td><td>{c.completitud}</td></tr>)}</tbody></table></>}</section>}
        {pantalla === "usuarios" && <section><h2>Usuarios</h2><table><thead><tr><th>Nombre</th><th>Correo</th><th>Rol</th><th>Activo</th></tr></thead><tbody>{usuarios.map(u => <tr key={u.id_usuario}><td>{u.nombre}</td><td>{u.email}</td><td>{u.rol}</td><td>{u.activo ? "Sí" : "No"}</td></tr>)}</tbody></table>
          <h3>Nuevo usuario</h3><form className="fila" onSubmit={e => { e.preventDefault(); const f = e.currentTarget; const d = new FormData(f); intentar(async () => { await api.crearUsuario(Object.fromEntries(d)); setUsuarios(await api.usuarios()); aviso("ok", "Usuario creado"); f.reset(); }); }}>
            <input name="nombre" placeholder="Nombre" required /><input name="email" type="email" placeholder="Correo" required /><select name="rol"><option>empleado</option><option>administrador</option></select><input name="password" type="password" placeholder="Contraseña (mín. 8)" minLength={8} required /><button className="principal">Crear</button></form></section>}
      </main></div></>);
}
