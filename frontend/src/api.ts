const BASE: string = (import.meta as any).env?.VITE_API ?? "http://localhost:8000";
let token = "";
export const setToken = (t: string) => { token = t; };

async function llamar<T = any>(ruta: string, init: RequestInit = {}): Promise<T> {
  const r = await fetch(BASE + ruta, { ...init, headers: { ...(init.headers ?? {}), Authorization: `Bearer ${token}` } });
  if (!r.ok) {
    let detalle = "Error inesperado";
    try { const j = await r.json(); detalle = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail); } catch { /* sin cuerpo */ }
    throw new Error(detalle);
  }
  return r.json();
}
export const login = async (email: string, password: string) => {
  const r = await fetch(BASE + "/auth/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) });
  if (!r.ok) throw new Error("Credenciales incorrectas");
  return r.json() as Promise<{ token: string; rol: string; nombre: string }>;
};
export const validarArchivo = (f: File) => { const d = new FormData(); d.append("archivo", f); return llamar("/cargas/validar", { method: "POST", body: d }); };
export const confirmar = () => llamar("/cargas/confirmar", { method: "POST" });
export const tablero = () => llamar("/tablero");
export const historial = (desde: string, hasta: string) => llamar(`/reportes/historial?desde=${desde}&hasta=${hasta}`);
export const usuarios = () => llamar("/admin/usuarios");
export const crearUsuario = (u: object) => llamar("/admin/usuarios", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(u) });
