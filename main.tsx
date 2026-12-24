import {version as reactVersion} from "react";

import {useChannel} from "./Updates";
import Dropdown from "./Dropdown";
import { listen } from "@tauri-apps/api/event";
import { SlidersHorizontal, Palette, Activity, Info } from "lucide-react";
import licenseText from "./runtime/licenses/LICENSE?raw";
import { getCurrentWindow } from "@tauri-apps/api/window";
import { LogicalSize } from "@tauri-apps/api/dpi";
import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { invoke, isTauri } from "@tauri-apps/api/core";
import {
  Cpu,
  UserRound,
  RotateCcw,
  Settings2,
  FolderOpen,
  Play,
  Search,
  Plus,
  Check,
  ChevronRight,
  Monitor,
  Sun,
  Moon,
  X,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "./style.css";
import {
  Star,
  LayoutGrid,
  List,
  MoreHorizontal,
  Files,
  Clock3,
  Folder,
} from "lucide-react";
import { useRef } from "react";
const themes: Record<string, string[]> = {
  Chiaro: ["#fafaf9", "#19191b", "#67686e", "#dededf", "#ebebec"],
  Carta: ["#faf4e7", "#392a21", "#725f4e", "#dfcfb6", "#ede2cb"],
  Salvia: ["#edf4ee", "#19372b", "#496559", "#c3d8c9", "#d9e9dc"],
  Scuro: ["#17181a", "#fafafa", "#a8aab0", "#343539", "#27292d"],
  Oceano: ["#101b30", "#ebf6ff", "#a0bad8", "#2e4465", "#1b3150"],
  Bosco: ["#10251f", "#e7f7e8", "#a1c4b0", "#37564d", "#1e3c32"],
  Notte: ["#08080b", "#fff", "#d0cdd9", "#595966", "#252332"],
};
const dark = (t: string) => ["Scuro", "Oceano", "Bosco", "Notte"].includes(t);
function ink(c: string) {
  const [r, g, b] = c
    .slice(1)
    .match(/../g)!
    .map((x) => parseInt(x, 16) / 255)
    .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return r * 0.2126 + g * 0.7152 + b * 0.0722 > 0.179 ? "#000" : "#fff";
}
function palette(t: string) {
  return Object.fromEntries(
    (themes[t] || []).map((c, i) => [
      ["--bg", "--ink", "--muted", "--line", "--wash"][i],
      c,
    ]),
  );
}

type Doc = {
  title: string;
  scenes: [string, string, string, number][];
  assets: Record<string, { color: string; radii: number[] }>;
};
type Entry = {
  group?:string;
  path: string;
  doc: Doc;
  alias?: string;
  fav?: boolean;
  tag?: string;
  used?: number;
};
const defaults = {
  schema:2, groups:[] as string[],
  theme: "Sistema",
  color: "#3864dc",
  name: "",
  folder: "",
  backend: "auto",
  ready: false, autoCheck:false,
  startup: "Tutti",
  fullscreen: true,
  fps: 60,
  hints: true,
  lastEngine: "",
  list: false,
  sort: "Recenti",
  files: [] as Entry[],
  info: "",
  result: "",
};
const native = isTauri();
const call = (op: string, path = "@", backend = "auto") =>
  invoke<string>("engine", { op, path, backend });

function Silk({ color = "#639aff", angle = 70 }) {
  return (
    <svg viewBox="-240 -240 480 480" aria-hidden="true">
      <g
        transform={"rotate(" + (-29 + (90 - angle) * 0.4) + ")"}
        fill="none"
        strokeWidth=".9"
      >
        {Array.from({ length: 104 }, (_, i) => {
          const a = i / 103,
            t = a * Math.PI * 2;
          return (
            <ellipse
              key={i}
              rx={149 + 37 * Math.sin(t)}
              ry={107 + 36 * Math.cos(t)}
              transform={"rotate(" + a * 165 + ")"}
              stroke={i % 17 === 0 ? "#fff" : color}
              opacity={0.33 + 0.45 * Math.sin(t) ** 2}
            />
          );
        })}
      </g>
    </svg>
  );
}
function App() {
  const [p, set] = useState<typeof defaults>(() => ({
    ...defaults,
    ...JSON.parse(localStorage.getItem("player2") || "{}"),
  }));
  const [page, go] = useState(p.ready ? 3 : 0),
    [busy, wait] = useState(""),
    [error, fail] = useState(""),
    [query, search] = useState("");
  const [verified, verify] = useState(false);
  const channel=useChannel(p.autoCheck,autoCheck=>save({autoCheck}));
  const [group,enter]=useState("");
  const [editing,edit]=useState<{old?:string,remove?:boolean,paths?:string[]}|null>(null);
  const groupDialog=useRef<HTMLDialogElement>(null);
  useEffect(()=>{if(editing)groupDialog.current?.showModal()},[editing]);
  useEffect(()=>{if(localStorage.player2&&!JSON.parse(localStorage.player2).schema)save({schema:2,groups:[]})},[]);
  function visit(g:string){enter(g);search("");filterBy("Tutti")}
  function drop(dest:string,other?:string){
    return {onDragOver:(e:React.DragEvent)=>{if(e.dataTransfer.types.includes("application/x-lume"))e.preventDefault()},
    onDrop:(e:React.DragEvent)=>{
      e.preventDefault();
      const path=e.dataTransfer.getData("application/x-lume");
      if(!p.files.some(x=>x.path===path)||path===other)return;
      if(other)edit({paths:[path,other]});
      else save({files:p.files.map(x=>x.path===path?{...x,group:dest}:x)});
    }}
  }
  async function importDoc(){
    if(!native)throw Error("Importazione disponibile nell’app desktop.");
    if(p.files.length>=150)throw Error("Raccolta piena.");
    const folder=p.folder||await invoke<string>("default_projects",{create:true});
    if(!p.folder)save({folder});
    const file=JSON.parse(await invoke<string>("import_doc",{folder}));
    if(file){await openFile(folder+"/"+file,false);visit("")}
  }
  const [suggested,suggest]=useState("");
  useEffect(()=>{
    if(native&&!p.folder)invoke<string>("default_projects",{create:false}).then(suggest).catch(()=>suggest(""));
  },[p.folder]);
  const setup = page === 0;
  const [windowInfo, windowStatus] = useState<string[][]>([]);
  useEffect(() => {
    if (!native) return;
    const win = getCurrentWindow();
    const wanted =
      p.theme === "Sistema" ? null : dark(p.theme) ? "dark" : "light";
    let alive = true;
    async function read() {
      try {
        const [actual, active] = await Promise.all([
          win.theme(),
          win.isFocused(),
        ]);
        if (alive)
          windowStatus([
            ["Tema richiesto", wanted || "Sistema"],
            ["Tema finestra", actual || "Non disponibile"],
            ["Finestra attiva", active ? "Sì" : "No"],
          ]);
      } catch {
        if (alive) windowStatus([["Stato finestra", "Non disponibile"]]);
      }
    }
    win
      .setTheme(wanted)
      .then(()=>invoke("appearance",{color:p.color,mode:wanted==="dark"?2:wanted==="light"?1:0}))
      .then(read)
      .catch((e) => {
        if (alive) fail(String(e));
      });
    const media = matchMedia("(prefers-color-scheme: dark)");
    media.addEventListener("change", read);
    window.addEventListener("focus", read);
    window.addEventListener("blur", read);
    return () => {
      alive = false;
      media.removeEventListener("change", read);
      window.removeEventListener("focus", read);
      window.removeEventListener("blur", read);
    };
  }, [p.theme,p.color]);
  useEffect(() => {
    if (!native) return;
    const win = getCurrentWindow();
    win
      .setSize(
        new LogicalSize(
          Math.min(setup ? 720 : 1120, screen.availWidth * 0.9),
          Math.min(setup ? 604 : 760, screen.availHeight * 0.86),
        ),
      )
      .then(() => win.center())
      .catch((e) => fail(String(e)))
      .then(()=>Promise.race([document.fonts.ready,new Promise(resolve=>setTimeout(resolve,1500))]))
      .then(()=>invoke("ready")).catch(e=>fail(String(e)));
  }, [setup]);
  function save(delta: Partial<typeof defaults>) {
    const next = {
      ...defaults,
      ...JSON.parse(localStorage.getItem("player2") || "{}"),
      ...delta,
    };
    localStorage.setItem("player2", JSON.stringify(next));
    set(next);
  }
  async function task(label: string, fn: () => Promise<void>) {
    if (busy) return;
    fail("");
    wait(label);
    try {
      await fn();
    } catch (e) {
      fail(String(e));
    } finally {
      wait("");
    }
  }
  function choose(folder: boolean) {
    task("Selezione…", async () => {
      if (!native)
        throw Error("Apri la versione desktop per selezionare file.");
      const path = await invoke<string>("select", { folder, base: p.folder });
      if (!path) return;
      if (folder) return save({ folder: path });
      await openFile(path, false);visit("");
    });
  }
  const [filter, filterBy] = useState(p.startup),
    [selected, select] = useState<Entry | null>(null);
  const [status, report] = useState(""),
    [checking, checkBusy] = useState(false);
  const stop = useRef(false),
    searchBox = useRef<HTMLInputElement>(null),
    modal = useRef<HTMLDialogElement>(null);
  const patch = (x: Entry, changes: Partial<Entry>) =>
    save({
      files: p.files.map((y) => (y.path === x.path ? { ...y, ...changes } : y)),
    });
  function show(x: Entry) {
    select(x);
    report(
      native
        ? "Controllo file…"
        : "Metadati locali · verifica disponibile sul desktop",
    );
    if (native)
      invoke<[number, number]>("details", { path: x.path, reveal: false })
        .then(([bytes, mtime]) =>
          report(
            bytes +
              " byte · Modificato " +
              new Date(mtime * 1000).toLocaleString("it-IT"),
          ),
        )
        .catch((e) => report(String(e)));
  }
  useEffect(() => {
    if (selected) modal.current?.showModal();
  }, [selected]);
  async function openFile(path: string, play: boolean, start = 1, fav?:boolean) {
    if (!native) throw Error("Usa l’app desktop per aprire file locali.");
    wait("Verifica del documento…");
    const doc = JSON.parse(await call("inspect", path));
    const old = p.files.find((x) => x.path === path);
    if (!old && p.files.length >= 150)
      throw Error("Raccolta piena. Rimuovi un riferimento prima di importare.");
    save({
      files: [
        { ...old, path, doc, fav:fav??old?.fav, used: Date.now() },
        ...p.files.filter((x) => x.path !== path),
      ],
    });
    if (!old) {
      filterBy("Tutti");
      search("");
    }
    if (play) {
      wait("Riproduzione · Esc per uscire");
      const out = await invoke<string>("engine", {
        op: "play",
        path,
        backend: p.backend,
        options: [start, p.fullscreen, p.fps, p.hints],
      });
      const last = JSON.parse(out.split("\n").at(-1)!);
      save({
        lastEngine: last.fallback
          ? "CPU · fallback da Auto"
          : last.engine === "GL"
            ? "OpenGL"
            : "CPU · selezionata",
      });
    }
  }
  function setStart(path: string, n: number) {
    select(null);
    task("Apertura…", () => openFile(path, true, n));
  }
  const queue = useRef<string[]>([]),
    reading = useRef(false);
  useEffect(() => {
    if (!native || page !== 3 || busy || selected) return;
    let off = false;
    async function poll() {
      if (reading.current || off) return;
      reading.current = true;
      try {
        if (!queue.current.length)
          queue.current.push(...(await invoke<string[]>("incoming")));
        if (!off && queue.current.length)
          await task("Apertura…", () => openFile(queue.current.shift()!, true));
      } catch (e) {
        fail(String(e));
      } finally {
        reading.current = false;
      }
    }
    poll();
    const id = setInterval(poll, 1500);
    return () => {
      off = true;
      clearInterval(id);
    };
  }, [page, busy, selected, p]);
  useEffect(() => {
    function keys(e: KeyboardEvent) {
      if (selected || busy || resetting) return;
      if (e.key === "Escape") {
        if (page === 4) gallery();
        else search("");
        return;
      }
      if (native) return;
      if (e.key === "F1" && !setup) {
        e.preventDefault();
        openSettings("Riproduzione");
        return;
      }
      if (page !== 3 || !(e.metaKey || e.ctrlKey)) return;
      const k = e.key.toLowerCase();
      if (["o", "f", ",", "1", "2"].includes(k)) e.preventDefault();
      if (k === "o") choose(false);
      if (k === "f") searchBox.current?.focus();
      if (k === ",") openSettings("Generali");
      if (k === "1" || k === "2") save({ list: k === "2" });
    }
    window.addEventListener("keydown", keys);
    return () => window.removeEventListener("keydown", keys);
  });
  function diagnose() {
    if (busy) return;
    verify(false);
    stop.current = false;
    checkBusy(true);
    task("Verifica del runtime…", async () => {
      if (!native) throw Error("Il runtime richiede l’app desktop.");
      if(!p.folder)save({folder:await invoke<string>("default_projects",{create:true})});
      const info = await call("check");
      const results: string[] = [];
      for (const b of ["cpu", "gl"]) {
        if (stop.current) throw Error("Verifica annullata");
        wait(
          b === "cpu"
            ? "Disegno in memoria…"
            : "Controllo OpenGL fuori schermo…",
        );
        try {
          results.push(await call("bench", "@", b));
        } catch (e) {
          results.push(b.toUpperCase() + " non verificato · " + String(e));
        }
      }
      if (stop.current) throw Error("Verifica annullata");
      const cpu = results[0].startsWith("CPU ·"),
        gl = results[1].startsWith("GL ·");
      if (!cpu && !gl) throw Error(results.join(" / "));
      const rec =
        cpu && (!gl || /llvmpipe|softpipe|swiftshader/i.test(results[1]))
          ? "cpu"
          : "auto";
      save({
        info,
        result:
          results.join("\n") + "\nProfilo consigliato · " + rec.toUpperCase(),
        backend: p.ready ? p.backend : rec,
      });
      verify(true);
    }).finally(() => checkBusy(false));
  }
  const cancelButton = checking && (
    <button
      onClick={() => {
        stop.current = true;
        invoke("cancel").catch((e) => fail(String(e)));
      }}
    >
      Interrompi
    </button>
  );
  const name = (x: Entry) => x.alias || x.doc.title;
  const tags = Array.from(new Set(p.files.map((x) => x.tag).filter(Boolean)));
  const items = p.files.filter(
    (x) =>
      (group ? x.group===group : !!query || filter!=="Tutti" || !x.group) &&
      (filter === "Tutti" ||
        (filter === "Preferiti" && x.fav) ||
        (filter === "tag:" + x.tag && x.tag)) &&
      [name(x), x.doc.title, x.tag, x.path.split(/[\\/]/).pop()]
        .join(" ")
        .toLowerCase()
        .includes(query.toLowerCase()),
  );
  if (p.sort === "Nome")
    items.sort((a, b) => name(a).localeCompare(name(b), "it"));
  if (p.sort === "Scene")
    items.sort((a, b) => b.doc.scenes.length - a.doc.scenes.length);
  const profile = (
    <>
      <label>
        Nome locale <small>Facoltativo</small>
        <input
          placeholder="Il tuo nome"
          value={p.name}
          maxLength={35}
          onChange={(e) => save({ name: e.target.value })}
        />
      </label>
      <label>
        Cartella dei progetti Lume
        <button
          disabled={!!busy}
          className="field"
          onClick={() => choose(true)}
        >
          <FolderOpen />
          <span title={p.folder||suggested}>{(p.folder||suggested).replace(/^\/(Users|home)\/[^/]+\//,"~/") || "Scegli una cartella"}</span>
          <ChevronRight />
        </button>
      </label>
      <small>
        Modifica con un clic. Alla verifica Lume crea la cartella se manca. Nessun file viene spostato.
      </small>
    </>
  );
  const [section, tab] = useState("Generali");
  const [build, versions] = useState(["0.2.1", "Non disponibile"]);
  const [resetting, reset] = useState(false);
  const [copyState, copied] = useState("");
  const confirmRef = useRef<HTMLDialogElement>(null);
  const reportRef = useRef<HTMLTextAreaElement>(null);
  const viewRef = useRef<HTMLDivElement>(null);
  const commands = useRef<(key: string) => void>(() => {});
  const openSettings = (name: string) => {
    tab(name);
    go(4);
  };
  commands.current = (key) => {
    if (busy || selected || setup || resetting) return;
    if (key === "prefs") openSettings("Generali");
    if (key === "keys") openSettings("Riproduzione");
    if (key === "system") openSettings("Sistema");
    if (key === "open") {
      go(3);
      choose(false);
    }
    if (key === "find") {
      go(3);
      requestAnimationFrame(() => searchBox.current?.focus());
    }
    if (key === "list" || key === "grid") {
      go(3);
      save({ list: key === "list" });
    }
  };
  useEffect(() => {
    if (!native) return;
    invoke<string[]>("versions")
      .then(versions)
      .catch((e) => fail(String(e)));
    const unlisten = listen<string>("player-action", (e) =>
      commands.current(e.payload),
    );
    return () => {
      unlisten.then((fn) => fn());
    };
  }, []);
  useEffect(() => {
    if (page === 4) {
      viewRef.current?.scrollTo(0, 0);
      copied("");
    }
  }, [section, page]);
  useEffect(() => {
    if (resetting) confirmRef.current?.showModal();
  }, [resetting]);
  useEffect(()=>{
    if(native&&page===4&&section==="Informazioni")call("check").then(info=>save({info})).catch(()=>save({info:""}));
  },[page,section]);
  const missing = "Non verificato";
  const versionOf = (component: string) =>
    p.info
      .split(" · ")
      .find((x) => x.startsWith(component + " "))
      ?.slice(component.length + 1) || missing;
  const osVersions = [
    ["Python", versionOf("Python")],
    ["Lume Core", versionOf("Core")],
    ["pygame-ce", versionOf("pygame-ce")],
    ["ModernGL", versionOf("ModernGL")],
    ["glcontext", versionOf("glcontext")],
    ["React", reactVersion],
    ["Tauri", build[1]],
  ];
  const results = p.result.split("\n");
  const gl = results.find((x) => x.startsWith("GL · "))?.split(" · ") || [];
  const cpu = results.find((x) => x.startsWith("CPU · "))?.split(" · ") || [];
  const measured = (values: string[]) =>
    values.find((x) => x.startsWith("mediana "))?.slice(8) || missing;
  const glRows = [
    ["Renderer OpenGL", gl[1] || missing],
    ["Versione GL / driver", gl.length > 4 ? gl[2] : missing],
    [
      "Tipo",
      gl[1]
        ? /llvmpipe|swiftshader|softpipe/i.test(gl[1])
          ? "Software"
          : "Accelerazione fisica non confermata"
        : missing,
    ],
  ];
  const performanceRows = [
    ["Superficie CPU", measured(cpu)],
    ["Framebuffer GL", measured(gl)],
    [
      "Profilo suggerito",
      results
        .find((x) => x.startsWith("Profilo consigliato"))
        ?.split(" · ")[1] || missing,
    ],
  ];
  const playbackRows = [
    [
      "Backend richiesto",
      (
        { auto: "Automatico", cpu: "CPU", gl: "OpenGL" } as Record<
          string,
          string
        >
      )[p.backend],
    ],
    ["Ultima riproduzione", p.lastEngine || "Nessuna registrata"],
    ["Canvas", "1280 × 720 px"],
    ["Limite", p.fps + " fps"],
  ];
  const summary = [
    ["Lume Player", build[0]],
    ...osVersions,
    ...glRows,
    ...performanceRows,
    ...playbackRows,
  ]
    .map(([label, value]) => label + ": " + value)
    .join("\n");
  const rows = (data: string[][]) => (
    <dl>
      {data.map(([label, value]) => (
        <div key={label}>
          <dt>{label}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  );
  const shortcuts = [
    ["Avanti / indietro", "Spazio, → / ←"],
    ["Vai a una scena", "Numero + Invio"],
    ["Cancella numero", "Backspace"],
    ["Prima / ultima", "Home / Fine"],
    ["Oscura e sospendi / riprendi", "B"],
    ["Inclinazione", "A / D"],
    ["Schermo intero", "F11"],
    ["Termina", "Esc"],
  ];
  const pages = [
    "Generali",
    "Aspetto",
    "Riproduzione",
    "Grafica",
    "Sistema",
    "Informazioni",
    "Manutenzione",
  ];
  const icons = [
    SlidersHorizontal,
    Palette,
    Play,
    Monitor,
    Activity,
    Info,
    RotateCcw,
  ];

  const check = (
    <>
      <button disabled={!!busy} className="soft" onClick={diagnose}>
        {error ? "Riprova" : p.info ? "Ripeti verifica" : "Verifica e misura"}
      </button>
    </>
  );
  const gallery = () => {
    fail("");
    go(3);
  };
  return (
    <main
      data-theme={p.theme}
      data-mac={native && navigator.platform.startsWith("Mac")}
      className={setup ? "first" : ""}
      style={
        {
          ...palette(p.theme),
          "--accent": p.color,
          "--on": ink(p.color),
          colorScheme:
            p.theme === "Sistema"
              ? undefined
              : dark(p.theme)
                ? "dark"
                : "light",
        } as React.CSSProperties
      }
    >
      <header data-tauri-drag-region="">
        <div className="brand" data-tauri-drag-region="">
          <span className="mark" aria-hidden="true" />
          Lume <small>Player</small>
        </div>
        {page === 3 ? (
          <>
            <div className="search">
              <Search />
              <input
                ref={searchBox}
                aria-label="Cerca"
                placeholder="Cerca"
                value={query}
                onChange={(e) => search(e.target.value)}
              />
            </div>
            <button
              aria-label="Impostazioni"
              onClick={() => openSettings("Generali")}
            >
              <Settings2 />{channel.version&&<span title="Aggiornamento disponibile">•</span>}
            </button>
            <button title="Aggiunge un riferimento all’originale" onClick={()=>choose(false)}>Apri</button>
            <button className="primary" title="Crea una copia locale e la aggiunge alla Raccolta. L’originale resta intatto." onClick={()=>task("Importazione…",importDoc)}>
              <Plus />Importa presentazione
            </button>
          </>
        ) : page === 4 ? (
          <button disabled={!!busy} onClick={gallery}>
            <X />
            Chiudi
          </button>
        ) : (
          null
        )}
      </header>
      <div
        key={page}
        className={page === 4 ? "content preferences" : "content"}
      >
        {setup ? (
          <section className="setup">
            <h2>Configura Lume Player</h2>
            <p>
              Le preferenze restano sul dispositivo. Puoi modificarle in
              Impostazioni.
            </p>
            <h3>
              <UserRound /> Spazio personale
            </h3>
            {profile}
            <h3>
              <Cpu /> Motore di riproduzione
            </h3>
            <div className="state" role="status">
              <span className={busy ? "pulse" : verified ? "ok" : ""} />
              {busy ||
                (verified
                  ? "Verifica completata · " + p.backend.toUpperCase()
                  : error
                    ? "Verifica richiesta"
                    : "Da verificare")}
            </div>
            {error && <pre role="alert">{error}</pre>}
            {verified ? (
              <details>
                <summary>Risultati e versioni</summary>
                {rows([...osVersions, ...performanceRows])}
              </details>
            ) : (
              <small>
                Il controllo avviene in memoria, senza aprire finestre.
              </small>
            )}
            <footer>
              {cancelButton}
              {p.ready ? (
                <button disabled={!!busy} onClick={gallery}>
                  Annulla
                </button>
              ) : (
                !native && <button onClick={gallery}>Anteprima web</button>
              )}
              {verified ? (
                <>
                  <button onClick={diagnose}>
                    <RotateCcw />
                    Ripeti
                  </button>
                  <button
                    className="primary"
                    onClick={() => {
                      save({ ready: true });
                      gallery();
                    }}
                  >
                    Apri raccolta
                  </button>
                </>
              ) : (
                <button
                  disabled={!!busy}
                  className="primary"
                  onClick={diagnose}
                >
                  {busy ? "Attendi…" : error ? "Riprova" : "Verifica e misura"}
                </button>
              )}
            </footer>
          </section>
        ) : page === 3 ? (
          <section className="gallery">
            <div className="toolbar">
              <h2 {...drop("")}>{group?<button onClick={()=>visit("")}>Raccolta / {group}</button>:"Raccolta"}</h2>
              {!group&&<button className="soft" onClick={()=>edit({})}>Nuovo gruppo</button>}
              {p.files.length > 0 && (<>
                  <Dropdown label="Filtra" value={filter} change={filterBy} options={[["Tutti","Tutti"],["Preferiti","Preferiti"],...tags.map((t):[string,string]=>["tag:"+t,"#"+t])]} />
                  <Dropdown label="Ordina" value={p.sort} change={sort=>save({sort})} options={[["Recenti","Recenti"],["Nome","Nome"],["Scene","Scene"]]} />
                  <button
                    aria-label="Griglia"
                    aria-pressed={!p.list}
                    onClick={() => save({ list: false })}
                  >
                    <LayoutGrid />
                  </button>
                  <button
                    aria-label="Lista"
                    aria-pressed={p.list}
                    onClick={() => save({ list: true })}
                  >
                    <List />
                  </button>
                </>
              )}
            </div>
            {editing&&<dialog ref={groupDialog} onClose={()=>edit(null)}>
              <form onSubmit={e=>{
                e.preventDefault();
                const old=editing.old;
                const next=editing.remove?"":String(new FormData(e.currentTarget).get("title")).trim();
                if(!editing.remove&&(!next||p.groups.some(g=>g!==old&&g.toLowerCase()===next.toLowerCase()))){
                  const input=e.currentTarget.elements.namedItem("title") as HTMLInputElement;input.setCustomValidity("Scegli un nome libero");input.reportValidity();return;
                }
                save({groups:old?p.groups.map(g=>g===old?next:g).filter(Boolean):[...p.groups,next],files:p.files.map(x=>(old?x.group===old:editing.paths?.includes(x.path))?{...x,group:next}:x)});
                groupDialog.current?.close();visit("");
              }}>
              {editing.remove?<p>Sciogliere «{editing.old}»? Le presentazioni torneranno nella Raccolta. I file resteranno intatti.</p>:<label>Nome gruppo<input autoFocus name="title" required maxLength={30} defaultValue={editing.old} onInput={e=>e.currentTarget.setCustomValidity("")}/></label>}
              <footer><button type="button" onClick={()=>groupDialog.current?.close()}>Annulla</button><button className={editing.remove?"danger":"primary"}>{editing.remove?"Sciogli":"Conferma"}</button></footer>
              </form></dialog>}
            {!p.files.length&&!group&&!p.groups.length ? (
              <div className="empty">
                <Files />
                <h3>La raccolta è vuota</h3>
                <p>
                  Qui trovi le presentazioni aperte o importate.
                  <br />
                  Apri conserva il riferimento. Importa crea una copia locale.
                </p>
                <button className="primary" onClick={() => choose(false)}>
                  <FolderOpen />
                  Apri file esterno
                </button>
              </div>
            ) : (
              <div className={p.list ? "rows" : "grid"}>
                {!group&&p.groups.filter(g=>g.toLowerCase().includes(query.toLowerCase())&&filter==="Tutti").map(g=>{
                  const members=p.files.filter(x=>x.group===g);
                  return <div className="project stack" key={g} {...drop(g)}>
                    <button className="item" onClick={()=>visit(g)}>
                      <div className="sheets" aria-hidden="true">
                        {!members.length?<span className="blankSheet"><Folder/></span>:
                          members.slice(0,3).reverse().map(x=>{
                            const [title,,asset,angle]=x.doc.scenes[0];
                            return <div key={x.path} className="cover"><strong>{title}</strong><Silk color={x.doc.assets[asset].color} angle={angle}/></div>
                          })}
                      </div>
                      <div className="meta"><b>{g}</b><small>{members.length===0?"Gruppo vuoto":members.length===1?"1 progetto":members.length+" progetti"}</small></div>
                    </button>
                    <div className="actions"><button aria-label="Rinomina gruppo" onClick={()=>edit({old:g})}><MoreHorizontal/></button>
                    <button aria-label="Sciogli gruppo" onClick={()=>edit({old:g,remove:true})}><X/></button></div>
                  </div>
                })}
                {items.map((x) => (
                  <div
                    className="project" draggable onDragStart={e=>e.dataTransfer.setData("application/x-lume",x.path)} {...(!group?drop("",x.path):{})}
                    key={x.path}
                    onContextMenu={(e) => {
                      e.preventDefault();
                      show(x);
                    }}
                  >
                    <button
                      className="item"
                      disabled={!!busy}
                      onClick={() =>
                        task("Apertura…", () => openFile(x.path, true))
                      }
                    >
                      <div className="cover">
                        <strong>{x.doc.scenes[0][0]}</strong>
                        <Silk
                          color={x.doc.assets[x.doc.scenes[0][2]].color}
                          angle={x.doc.scenes[0][3]}
                        />
                        <Play />
                      </div>
                      <div className="meta">
                        <b>{name(x)}</b>
                        <small>
                          {x.doc.scenes.length} scene{" "}
                          {x.tag ? " · #" + x.tag : ""}
                        </small>
                      </div>
                      {p.list && (
                        <small>
                          {x.used
                            ? new Date(x.used).toLocaleDateString("it-IT")
                            : "—"}
                        </small>
                      )}
                    </button>
                    <div className="actions">
                      <button
                        aria-label="Preferito"
                        aria-pressed={!!x.fav}
                        onClick={() => patch(x, { fav: !x.fav })}
                      >
                        <Star fill={x.fav ? "currentColor" : "none"} />
                      </button>
                      {x.group&&<button title="Togli dal gruppo" aria-label="Togli dal gruppo" onClick={()=>patch(x,{group:""})}><X/></button>}
                      <button aria-label="Dettagli" onClick={() => show(x)}>
                        <MoreHorizontal />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
            {(group||query||filter!=="Tutti") && !items.length && (group||filter!=="Tutti"||!p.groups.some(g=>g.toLowerCase().includes(query.toLowerCase()))) && (
              <div className="empty">
                {group&&!query&&filter==="Tutti"?"Gruppo vuoto. Torna alla Raccolta e trascina una presentazione sul gruppo.":"Nessuna corrispondenza"}
                <button
                  onClick={() => {
                    search("");
                    filterBy("Tutti");
                  }}
                >
                  Mostra tutti
                </button>
              </div>
            )}
            {selected && (
              <dialog
                ref={modal}
                onClose={() => select(null)}
                aria-label="Dettagli progetto"
              >
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    const data = new FormData(e.currentTarget);
                    patch(selected, {
                      alias: String(data.get("alias")).trim(),
                      tag: String(data.get("tag")).trim(),
                    });
                    filterBy("Tutti");
                    search("");
                    select(null);
                  }}
                >
                  <div className="row">
                    <b>{selected.doc.title}</b>
                    <button
                      type="button"
                      aria-label="Chiudi dettagli"
                      onClick={() => select(null)}
                    >
                      <X />
                    </button>
                  </div>
                  <small>
                    <span className="fileLine" title={selected.path} tabIndex={0}>{selected.path.split("/").pop()}</span>
                    <span className="fileLine" title={selected.path} tabIndex={0}>{selected.path.slice(0,selected.path.lastIndexOf("/"))}</span>
                    {status}
                  </small>
                  {(status.startsWith("Questo documento")||status.startsWith("File non trovato")||status.startsWith("Accesso negato"))&&
                    <button className="soft" type="button" onClick={()=>{select(null);choose(false)}}>Apri…</button>}
                  <label>
                    Nome nella raccolta
                    <input
                      name="alias"
                      maxLength={60}
                      defaultValue={name(selected)}
                    />
                  </label>
                  <label>
                    Etichetta
                    <input
                      name="tag"
                      maxLength={30}
                      defaultValue={selected.tag}
                    />
                  </label>
                  <small>
                    Le modifiche riguardano solo la raccolta. Il file originale
                    rimane intatto.
                  </small>
                  {native && (
                    <div className="starter">
                      <label>
                        Scena iniziale
                        <Dropdown label="Scena iniziale" name="start" options={selected.doc.scenes.map((r,i)=>[String(i+1),(i+1)+" · "+r[0]])} />
                      </label>
                      <button
                        type="button"
                        className="primary"
                        onClick={(e) => {
                          const n = Number(
                            new FormData(e.currentTarget.form!).get("start"),
                          );
                          setStart(selected.path, n);
                        }}
                      >
                        Presenta
                      </button>
                    </div>
                  )}
                  {native && (
                    <button
                      type="button"
                      onClick={() =>
                        invoke("details", {
                          path: selected.path,
                          reveal: true,
                        }).catch((e) => report(String(e)))
                      }
                    >
                      <Folder />
                      Mostra nella cartella
                    </button>
                  )}
                  <footer>
                    <button
                      type="button"
                      onClick={() => {
                        save({
                          files: p.files.filter(
                            (x) => x.path !== selected.path,
                          ),
                        });
                        select(null);
                        filterBy("Tutti");
                      }}
                    >
                      Rimuovi dalla raccolta
                    </button>
                    <button className="primary">Salva</button>
                  </footer>
                </form>
              </dialog>
            )}
          </section>
        ) : (
          <section className="settings">
            <nav aria-label="Preferenze">
              <h2>Impostazioni</h2>
              {pages.map((name, i) => {
                const Icon = icons[i];
                return (
                  <button
                    key={name}
                    aria-current={section === name ? "page" : undefined}
                    onClick={() => tab(name)}
                  >
                    <Icon />
                    {name}
                  </button>
                );
              })}
            </nav>
            <div className="settingsBody" ref={viewRef} tabIndex={0}>
              <section className="prefs" key={section}>
                <h2>
                  {section === "Sistema" ? "Sistema e diagnostica" : section}
                </h2>
                {section === "Generali" && (
                  <>
                    <h3>Profilo e progetti</h3>
                    {profile}
                    <h3>Raccolta</h3>
                    <label className="setting">
                      All’avvio
                      <Dropdown label="All’avvio" value={p.startup} change={startup=>save({startup})} options={[["Tutti","Tutti"],["Preferiti","Preferiti"]]} />
                    </label>
                    <label className="setting">
                      Ordina per
                      <Dropdown label="Ordina per" value={p.sort} change={sort=>save({sort})} options={[["Recenti","Recenti"],["Nome","Nome"],["Scene","Scene"]]} />
                    </label>
                    <small>
                      Recenti porta in alto le presentazioni aperte o importate
                      per ultime.
                    </small>
                  </>
                )}
                {section === "Aspetto" && (
                  <>
                    {" "}
                    <div className="themes">
                      {["Sistema", ...Object.keys(themes)].map((t) => (
                        <button
                          key={t}
                          aria-pressed={p.theme === t}
                          onClick={() => save({ theme: t })}
                        >
                          <span style={palette(t)}>
                            {t === "Sistema" ? (
                              <Monitor />
                            ) : (
                              <>
                                <i />
                                <i />
                                <i />
                              </>
                            )}
                          </span>
                          {t}
                        </button>
                      ))}
                    </div>
                    <h3>Accento</h3>
                    <div className="colors">
                      {[
                        "#3864dc",
                        "#7743cb",
                        "#087967",
                        "#b74339",
                        "#be397a",
                        "#cf6115",
                        "#edba35",
                        "#82d5a8",
                        "#1e91b2",
                        "#80afff",
                        "#bf9cff",
                        "#575966",
                      ].map((color, i) => (
                        <button
                          className="dot"
                          key={color}
                          aria-label={
                            [
                              "Blu",
                              "Viola",
                              "Verde",
                              "Corallo",
                              "Rosa",
                              "Arancio",
                              "Ambra",
                              "Menta",
                              "Ciano",
                              "Cielo",
                              "Lilla",
                              "Grafite",
                            ][i]
                          }
                          style={{ background: color, color: ink(color) }}
                          aria-pressed={color === p.color}
                          onClick={() => save({ color })}
                        >
                          {color === p.color && <Check />}
                        </button>
                      ))}
                      <label>
                        Personalizzato
                        <input
                          aria-label="Colore personalizzato"
                          type="color"
                          value={p.color}
                          onChange={(e) => save({ color: e.target.value })}
                        />
                      </label>
                    </div>
                  </>
                )}
                {section === "Riproduzione" && (
                  <>
                    <h3>Presentazione</h3>
                    <label className="setting">
                      Avvio
                      <Dropdown label="Avvio" value={p.fullscreen?"full":"window"} change={v=>save({fullscreen:v==="full"})} options={[["full","Schermo intero"],["window","Finestra"]]} />
                    </label>
                    <label className="setting">
                      Mostra i comandi sulla scena
                      <input
                        type="checkbox"
                        checked={p.hints}
                        onChange={(e) => save({ hints: e.target.checked })}
                      />
                    </label>
                    <small>
                      Per iniziare da una scena specifica, scegli Dettagli nel
                      menu del progetto.
                    </small>
                    <h3>Comandi del relatore</h3>
                    {rows(shortcuts)}
                    <small>
                      Durante lo schermo nero l’animazione resta in pausa. Premi
                      B per riprendere dallo stesso punto.
                    </small>
                  </>
                )}
                {section === "Grafica" && (
                  <>
                    <h3>Rendering</h3>
                    <label className="setting">
                      Backend
                      <Dropdown label="Backend" value={p.backend} change={backend=>save({backend})} options={[["auto","Automatico"],["gl","OpenGL"],["cpu","Software CPU"]]} />
                    </label>
                    <small>
                      {p.backend === "auto"
                        ? "Prova OpenGL e passa alla CPU se il contesto non è disponibile."
                        : p.backend === "gl"
                          ? "Richiede OpenGL. In caso di errore seleziona Automatico."
                          : "Usa pygame-ce sulla CPU anche se OpenGL è disponibile."}
                    </small>
                    {rows(playbackRows.slice(1, 2))}
                    <h3>Uscita video</h3>
                    {rows(playbackRows.slice(2, 3))}
                    <label className="setting">
                      Limite fotogrammi
                      <Dropdown label="Limite fotogrammi" value={p.fps} change={v=>save({fps:Number(v)})} options={[["60","60 fps"],["30","30 fps"]]} />
                    </label>
                    <small>
                      La risoluzione interna è fissa. Il limite non indica la
                      frequenza raggiunta.
                    </small>
                    <h3>Contesto fuori schermo</h3>
                    {rows(glRows)}
                    <button className="soft" onClick={() => tab("Sistema")}>
                      Apri diagnostica
                    </button>
                  </>
                )}
                {section === "Sistema" && (
                  <>
                    <h3>Versioni installate</h3>
                    {rows(osVersions)}
                    <h3>Ultima verifica silenziosa</h3>
                    {rows(performanceRows)}
                    <small>
                      Mediana di 30 campioni. CPU e OpenGL svolgono prove
                      diverse. Il risultato fuori schermo può differire dalla
                      proiezione.
                    </small>
                    <div className="tools">
                      {check}
                      <button
                        onClick={async () => {
                          try {
                            await navigator.clipboard.writeText(summary);
                            copied("Report copiato");
                          } catch {
                            copied("Seleziona e copia il testo qui sotto");
                            requestAnimationFrame(() =>
                              reportRef.current?.select(),
                            );
                          }
                        }}
                      >
                        Copia report
                      </button>
                    </div>
                    <small role="status">{copyState}</small>
                    <details
                      open={copyState.startsWith("Seleziona") || undefined}
                    >
                      <summary>Anteprima del report</summary>
                      <textarea
                        aria-label="Report"
                        ref={reportRef}
                        readOnly
                        value={summary}
                      />
                    </details>
                    {native && (
                      <details>
                        <summary>Finestra e tema nativo</summary>
                        {rows(windowInfo)}
                      </details>
                    )}
                    <small>
                      Il report esclude nome del profilo, cartelle, titoli e
                      percorsi.
                    </small>
                  </>
                )}
                {section === "Informazioni" && (
                  <>
                    <h3>Lume Player {build[0]}</h3>
                    <p>Riproduzione locale di documenti Lume v1.</p>
                    {rows(osVersions)}
                    {channel.ui}
                    <h3>Licenze</h3>
                    {rows([
                      ["Lume Core · Lume Studio", "Apache-2.0"],
                      ["Python", "PSF"],
                      ["pygame-ce", "LGPL-2.1 o successiva"],
                      ["ModernGL e glcontext", "MIT"],
                      ["Tauri", "MIT / Apache-2.0"],
                      ["React", "MIT"],
                      ["Inter", "OFL 1.1"],
                      ["Lucide", "ISC / MIT"],
                    ])}
                    <details>
                      <summary>Licenza di Lume Core</summary>
                      <pre>{licenseText}</pre>
                    </details>
                  </>
                )}
                {section === "Manutenzione" && (
                  <>
                    <h3>Controlli</h3>
                    <p>
                      Verifica il runtime prima di modificare la configurazione.
                    </p>
                    <button className="soft" onClick={() => tab("Sistema")}>
                      Sistema e diagnostica
                    </button>
                    <h3>Configurazione e ripristino</h3>
                    <p>
                      Rivedi il profilo, la cartella dei progetti e la verifica
                      iniziale.
                    </p>
                    <button
                      className="soft"
                      disabled={!!busy}
                      onClick={() => {
                        fail("");
                        verify(false);
                        go(0);
                      }}
                    >
                      Riconfigura Lume
                    </button>
                    <p>
                      Azzera il profilo e torna alla configurazione iniziale.
                    </p>
                    <button
                      className="soft"
                      disabled={!!busy}
                      onClick={() => reset(true)}
                    >
                      Ripristina tutte le impostazioni…
                    </button>
                    {resetting && (
                      <dialog
                        ref={confirmRef}
                        aria-label="Conferma ripristino"
                        onClose={() => reset(false)}
                      >
                        <b>Ripristinare Lume?</b>
                        <p>
                          Saranno azzerati profilo, tema, impostazioni, cartella selezionata, autorizzazioni, gruppi, preferiti, recenti e riferimenti. Dovrai riaprire i documenti. Nessun file o cartella sul disco verrà cancellato.
                        </p>
                        <footer>
                          <button autoFocus onClick={() => reset(false)}>
                            Annulla
                          </button>
                          <button
                            className="danger"
                            onClick={()=>task("Ripristino…",async()=>{
                              queue.current=[];
                              if(native)await invoke("reset_access");
                              localStorage.removeItem("player2");localStorage.removeItem("lastCheck");
                              location.reload();
                            }).finally(()=>reset(false))}
                          >
                            Ripristina
                          </button>
                        </footer>
                      </dialog>
                    )}
                  </>
                )}
              </section>
            </div>
          </section>
        )}
      </div>
      {!setup && (busy || error) && (
        <aside role="status">
          {busy || error}
          {cancelButton}
          {error && (
            <button aria-label="Chiudi errore" onClick={() => fail("")}>
              <X />
            </button>
          )}
        </aside>
      )}
    </main>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
