/**
 * Arcano Hinges & Hexes, por Arcano Lab — 1.0.0 (Foundry VTT v14 · dnd5e 5.x)
 *
 *  - Ícone por tipo de porta (trancada usa o cadeado padrão do Foundry)
 *  - Sons próprios por tipo (CC0), registrados em CONFIG.Wall.doorSounds
 *  - Armadilha na porta: explosão, raio ou dardo, com dano e área automáticos
 *  - Botão de espiar ao lado da porta: rola Percepção; se passar na CD, a visão atravessa a porta por alguns segundos
 *  - Shift + clique direito na porta (mestre): liga/desliga o botão de espiar
 *
 * Pontos de encaixe no core (conferidos no código da v14):
 *  CONFIG.Canvas.doorControlClass · CONFIG.controlIcons · CONFIG.Wall.doorSounds · renderWallConfig · updateWall
 */

const MOD = "arcano-hinges-hexes";
/** ID das primeiras versões: as portas e as configurações antigas são copiadas para o ID atual */
const OLD_ID = "arcano-doors";
const ROOT = `modules/${MOD}`;
const ICONS = `${ROOT}/icons`;
const SFX = `${ROOT}/sounds`;

/* -------------------------------------------- */
/*  Catálogo                                    */
/* -------------------------------------------- */

/** Conjuntos de som do Arcano Lab (arquivos em sounds/doors/<set>/<ação>-N.ogg). */
const SOUND_SETS = {
  wood: {open: 3, close: 4, lock: 1, unlock: 1, test: 1},
  "wood-creaky": {open: 3, close: 2, lock: 1, unlock: 1, test: 1},
  "wood-heavy": {open: 2, close: 4, lock: 1, unlock: 1, test: 1},
  metal: {open: 3, close: 3, lock: 1, unlock: 1, test: 1},
  bars: {open: 2, close: 2, lock: 2, unlock: 2, test: 2},
  stone: {open: 3, close: 2, lock: 1, unlock: 1, test: 1},
  cloth: {open: 2, close: 2, lock: 1, unlock: 1, test: 1},
  slide: {open: 1, close: 1, lock: 1, unlock: 1, test: 1},
  window: {open: 2, close: 2, lock: 1, unlock: 1, test: 1},
  hatch: {open: 2, close: 2, lock: 1, unlock: 1, test: 1},
  vault: {open: 2, close: 2, lock: 1, unlock: 2, test: 1}
};
const soundKey = set => `arcano-${set}`;

/** Tipo de porta → conjunto de som (arcano-* = nosso; outros = do próprio Foundry). */
const TYPES = {
  wood: "arcano-wood",
  iron: "arcano-metal",
  window: "arcano-window",
  portcullis: "arcano-bars",
  trapdoor: "arcano-wood-heavy",
  "secret-stone": "arcano-stone",
  double: "arcano-wood-heavy",
  sliding: "arcano-slide",
  curtain: "arcano-cloth",
  "magic-barrier": "magicWall",
  cell: "arcano-bars",
  "wall-gate": "arcano-wood-heavy",
  saloon: "arcano-wood-creaky",
  round: "arcano-wood",
  crypt: "arcano-stone",
  drawbridge: "arcano-bars",
  vault: "arcano-vault",
  scifi: "futuristicFast",
  portal: "futuristicForcefield",
  cave: "arcano-stone",
  "sewer-grate": "arcano-hatch",
  tree: "arcano-wood-creaky",
  tent: "arcano-cloth",
  bookshelf: "arcano-stone",
  "ship-hatch": "arcano-hatch",
  "garden-gate": "arcano-bars"
};

/**
 * Efeitos de armadilha e seus valores iniciais.
 * mode: "area" (todos no raio fazem teste de resistência) · "single" (ataque contra quem abriu) · "alarm" (só avisa)
 * condition: condição aplicada em quem falhar (id de CONFIG.statusEffects)
 */
const TRAP_EFFECTS = {
  explosion: {mode: "area", damage: "4d6", type: "fire", radius: 10, save: "dex", dc: 13, condition: "", sounds: 3},
  lightning: {mode: "area", damage: "3d8", type: "lightning", radius: 10, save: "dex", dc: 13, condition: "", sounds: 3},
  dart: {mode: "single", damage: "2d4", type: "piercing", attack: 8, condition: "", sounds: 3},
  poison: {mode: "area", damage: "2d10", type: "poison", radius: 15, save: "con", dc: 13, condition: "poisoned", sounds: 3},
  frost: {mode: "area", damage: "3d6", type: "cold", radius: 10, save: "con", dc: 13, condition: "", sounds: 2},
  thunder: {mode: "area", damage: "2d8", type: "thunder", radius: 10, save: "con", dc: 13, condition: "prone", sounds: 2},
  rocks: {mode: "area", damage: "4d10", type: "bludgeoning", radius: 10, save: "dex", dc: 15, condition: "prone", sounds: 3},
  blade: {mode: "single", damage: "2d10", type: "slashing", attack: 8, condition: "", sounds: 3},
  net: {mode: "area", damage: "", type: "bludgeoning", radius: 10, save: "dex", dc: 13, condition: "restrained", sounds: 2},
  sleep: {mode: "area", damage: "", type: "poison", radius: 15, save: "con", dc: 13, condition: "unconscious", sounds: 2},
  alarm: {mode: "alarm", damage: "", type: "thunder", sounds: 2}
};

/** Animações do JB2A (versão gratuita) usadas se Sequencer + JB2A estiverem ativos. */
const JB2A = "modules/JB2A_DnD5e/Library";
const VFX = {
  explosion: {area: `${JB2A}/3rd_Level/Fireball/FireballExplosion_01_Orange_800x800.webm`, scale: 1.2},
  lightning: {arc: `${JB2A}/Generic/Lightning/ElectricArc01_01_Regular_Blue_1600x500.webm`,
    target: `${JB2A}/Generic/Lightning/LightningStrike01_01_Regular_Blue_800x800.webm`},
  dart: {shot: `${JB2A}/Generic/Weapon_Attacks/Ranged/Arrow01_01_Regular_White_15ft_1000x400.webm`},
  blade: {shot: `${JB2A}/Generic/Weapon_Attacks/Ranged/Dagger01_01_Regular_White_15ft_1000x400.webm`},
  poison: {area: `${JB2A}/1st_Level/Fog_Cloud/FogCloud_01_White_800x800.webm`, tint: "#7bd34a", scale: 1.1},
  frost: {area: `${JB2A}/Generic/Impact/FrostImpact_01_Regular_White_600x600.webm`, scale: 1.2},
  thunder: {area: `${JB2A}/1st_Level/Thunderwave/Thunderwave_01_Bright_Blue_Center_600x600.webm`, scale: 1.1},
  rocks: {area: `${JB2A}/Generic/Impact/GroundCrackImpact_01_Regular_Orange_600x600.webm`, scale: 1.0},
  net: {target: `${JB2A}/2nd_Level/Web/Web_01_White_01_400x400.webm`},
  sleep: {area: `${JB2A}/1st_Level/Sleep/Cloud01_01_Regular_Pink_400x400.webm`, scale: 1.1}
};

const BADGE = 22;
const BADGE_OUT = 8;
const PEEK = 18;

const typeIcon = (type, key) => `${ICONS}/${type}-${key}.svg`;
const TRAP_BADGE = `${ICONS}/trap.svg`;
const PEEK_ICON = `${ICONS}/peek.svg`;
const PATREON_URL = "https://www.patreon.com/arcanolab";
const BRAND_LOGO = `modules/${MOD}/assets/arcanolab.svg`;

/** Assinatura Arcano Lab com link do Patreon (janela da porta e configurações do módulo) */
const signatureHTML = () => `
  <footer class="hnh-signature">
    <div class="hnh-sig-brand">
      <img src="${BRAND_LOGO}" alt="Arcano Lab">
      <div>
        <strong>Arcano Hinges &amp; Hexes</strong>
        <span>${L("Signature.by")}</span>
        <em>${L("Signature.tagline")}</em>
      </div>
    </div>
    <a class="hnh-sig-patreon" href="${PATREON_URL}" target="_blank" rel="noopener">
      <i class="fa-brands fa-patreon"></i> ${L("Signature.cta")}
    </a>
  </footer>`;

function injectSettingsSignature(app, element) {
  const root = element instanceof HTMLElement ? element : element?.[0];
  const input = root?.querySelector(`[name="${MOD}.language"]`);
  if ( !input ) return;
  const container = input.closest(".tab[data-tab]") ?? input.closest("section") ?? input.closest(".form-group")?.parentElement;
  if ( !container || container.querySelector(".hnh-signature") ) return;
  const wrap = document.createElement("div");
  wrap.className = "arcano-hinges-hexes hnh-settings-sig";
  wrap.innerHTML = signatureHTML();
  container.append(wrap);
}

/* Idioma do módulo: segue o Foundry ou é forçado (en / pt-BR) na configuração do módulo */
const LANGS = {auto: "ARCANOHINGESHEXES.Language.auto", en: "English", "pt-BR": "Português (Brasil)"};
let LANG_DICT = null;
const tr = key => {
  if ( LANG_DICT ) {
    const v = foundry.utils.getProperty(LANG_DICT, key);
    if ( typeof v === "string" ) return v;
  }
  return game.i18n.localize(key);
};
const L = key => tr(`ARCANOHINGESHEXES.${key}`);
const F = (key, data = {}) => Object.entries(data).reduce((str, [k, v]) => str.replaceAll(`{${k}}`, v), L(key));

async function loadModuleLanguage() {
  const lang = game.settings.get(MOD, "language");
  if ( !(lang in LANGS) || (lang === "auto") ) return;
  try {
    const res = await fetch(`modules/${MOD}/lang/${lang}.json`);
    LANG_DICT = await res.json();
  } catch(err) { console.warn(`${MOD} | não foi possível carregar o idioma ${lang}`, err); }
  relabelSettings();
}

/** Traduz nome, dica e opções das configurações do módulo no idioma escolhido */
function relabelSettings() {
  for ( const [id, setting] of game.settings.settings ) {
    if ( !id.startsWith(`${MOD}.`) ) continue;
    if ( setting._adName === undefined ) { setting._adName = setting.name; setting._adHint = setting.hint; }
    setting.name = tr(setting._adName);
    setting.hint = tr(setting._adHint);
  }
  const type = game.settings.settings.get(`${MOD}.defaultType`);
  if ( type ) type.choices = {core: L("CoreIcons"), ...Object.fromEntries(Object.keys(TYPES).map(t => [t, L(`Type.${t}`)]))};
  const lang = game.settings.settings.get(`${MOD}.language`);
  if ( lang ) lang.choices = {...LANGS, auto: L("Language.auto")};
}
const pick = arr => arr[Math.floor(Math.random() * arr.length)];

/* -------------------------------------------- */
/*  Leitura dos dados da parede                 */
/* -------------------------------------------- */

/** Como os tokens ficam quando a armadilha dispara */
const LOCK_MODES = {none: "Lock.none", timed: "Lock.timed", pause: "Lock.pause"};

function getType(doc) {
  const own = doc.getFlag(MOD, "type");
  if ( own && (own in TYPES) ) return own;
  if ( own === "core" ) return null;
  const fallback = game.settings.get(MOD, "defaultType");
  return (fallback in TYPES) ? fallback : null;
}

function getTrap(doc) {
  const t = doc.getFlag(MOD, "trap") ?? {};
  const effect = (t.effect in TRAP_EFFECTS) ? t.effect : "explosion";
  const d = TRAP_EFFECTS[effect];
  const num = (v, fb) => (v === "" || v === null || v === undefined || Number.isNaN(Number(v))) ? fb : Number(v);
  return {
    armed: !!t.armed,
    effect,
    damage: ((t.damage ?? d.damage) || "").toString().trim(),
    type: t.type || d.type,
    radius: num(t.radius, d.radius ?? 10),
    save: t.save || d.save || "dex",
    dc: num(t.dc, d.dc ?? 13),
    attack: num(t.attack, d.attack ?? 5),
    condition: (t.condition ?? d.condition ?? ""),
    once: t.once ?? true,
    gmTriggers: !!t.gmTriggers,
    speed: Math.min(Math.max(num(t.speed, 1), 0.25), 4),
    lock: (t.lock in LOCK_MODES) ? t.lock : (d.mode === "alarm" ? "none" : "timed"),
    lockSeconds: Math.max(num(t.lockSeconds, 6), 1)
  };
}

const hasPeek = doc => !!doc.getFlag(MOD, "peek");

function getPeek(doc) {
  const p = doc.getFlag(MOD, "peekCfg") ?? {};
  const n = (v, fb) => (v === "" || v === null || v === undefined || Number.isNaN(Number(v))) ? fb : Number(v);
  return {dc: n(p.dc, 15), seconds: n(p.seconds, 10)};
}

/** Ícone da porta para o usuário atual, ou null para deixar o core decidir (inclusive o cadeado). */
/* -------------------------------------------- */
/*  Porta quebrada                              */
/* -------------------------------------------- */

/** Material de cada tipo, para o som de quebrar */
const BREAK_MATERIAL = {
  iron: "metal", portcullis: "metal", cell: "metal", vault: "metal", "sewer-grate": "metal", "ship-hatch": "metal",
  scifi: "metal", "secret-stone": "stone", crypt: "stone", cave: "stone", window: "glass", "magic-barrier": "glass",
  portal: "glass", curtain: "cloth", tent: "cloth"
};
const BREAK_SOUNDS = {wood: 2, metal: 2, stone: 2, glass: 2, cloth: 2};

const isBroken = doc => !!doc.getFlag(MOD, "broken");

function playBreakSound(doc) {
  const mat = BREAK_MATERIAL[getType(doc)] ?? "wood";
  const src = `${SFX}/break/${mat}-${1 + Math.floor(Math.random() * BREAK_SOUNDS[mat])}.ogg`;
  foundry.audio.AudioHelper.play({src, volume: 0.9, autoplay: true, loop: false}, true);
}

/** Mestre: quebra a porta (abre e não fecha mais) ou conserta uma porta quebrada */
async function toggleBroken(doc) {
  if ( isBroken(doc) ) {
    await doc.update({[`flags.${MOD}.broken`]: false});
    ui.notifications.info(L("Broken.repaired"));
    return;
  }
  await doc.update({ds: CONST.WALL_DOOR_STATES.OPEN, [`flags.${MOD}.broken`]: true}, {sound: false});
  playBreakSound(doc);
  ui.notifications.info(L("Broken.done"));
}

/** Ninguém fecha nem tranca uma porta quebrada (o mestre conserta com Shift + clique) */
function onPreUpdateWall(doc, changes, options) {
  if ( !isBroken(doc) || !("ds" in changes) ) return;
  if ( changes.ds === CONST.WALL_DOOR_STATES.OPEN ) return;
  if ( foundry.utils.getProperty(changes, `flags.${MOD}.broken`) === false ) return;
  ui.notifications.warn(L("Broken.cantClose"));
  return false;
}

function iconFor(doc) {
  const type = getType(doc);
  if ( isBroken(doc) ) return typeIcon(type ?? "wood", "broken");
  if ( !type ) return null;
  const ds = CONST.WALL_DOOR_STATES;
  let s = doc.ds;
  if ( !game.user.isGM && (s === ds.LOCKED) ) s = ds.CLOSED;     // jogador vê trancada como fechada
  if ( s === ds.LOCKED ) return null;                              // mestre vê o cadeado padrão
  if ( (doc.door === CONST.WALL_DOOR_TYPES.SECRET) && (s !== ds.OPEN) && (type !== "secret-stone") ) return null;
  return typeIcon(type, s === ds.OPEN ? "open" : "closed");
}

/* -------------------------------------------- */
/*  Ícone da porta no canvas                    */
/* -------------------------------------------- */

function defineDoorControl() {
  const Base = CONFIG.Canvas.doorControlClass;
  const {getTexture, loadTexture} = foundry.canvas;

  return class ArcanoDoorControl extends Base {

    /** @override */
    _getTexture() {
      const path = iconFor(this.wall.document);
      if ( !path ) return super._getTexture();
      const tex = getTexture(path);
      if ( tex ) return tex;
      loadTexture(path).then(t => { if ( t && this.icon && !this.destroyed ) this.icon.texture = t; });
      return super._getTexture();
    }

    /** @override */
    async draw() {
      await super.draw();
      const s = canvas.dimensions.uiScale;
      const doc = this.wall.document;

      // Badge de armadilha armada (só o mestre vê)
      const trapped = game.user.isGM && getTrap(doc).armed;
      this.arcanoTrap = await this.#sprite(this.arcanoTrap, trapped ? TRAP_BADGE : null,
        -BADGE_OUT * s, -BADGE_OUT * s, BADGE * s);
      if ( this.arcanoTrap ) this.arcanoTrap.alpha = this.icon?.alpha ?? 0.6;

      // Botão de espiar ao lado da porta (some quando a porta está aberta)
      const peek = hasPeek(doc) && (doc.ds !== CONST.WALL_DOOR_STATES.OPEN);
      this.arcanoPeek = await this.#sprite(this.arcanoPeek, peek ? PEEK_ICON : null,
        41 * s, ((40 - PEEK) / 2) * s, PEEK * s);
      if ( this.arcanoPeek ) this.arcanoPeek.alpha = this.icon?.alpha ?? 0.6;
      this.hitArea = new PIXI.Rectangle(-2 * s, -2 * s, (44 + (peek ? PEEK : 0)) * s, 44 * s);
      return this;
    }

    async #sprite(sprite, path, x, y, size) {
      sprite ??= this.addChild(new PIXI.Sprite());
      sprite.visible = !!path;
      if ( !path ) return sprite;
      const tex = getTexture(path) ?? await loadTexture(path);
      if ( tex && !this.destroyed ) sprite.texture = tex;
      sprite.width = sprite.height = size;
      sprite.position.set(x, y);
      return sprite;
    }

    /** O clique caiu sobre o botão de espiar? */
    #onPeek(event) {
      if ( !this.arcanoPeek?.visible ) return false;
      const p = event.getLocalPosition?.(this);
      return !!p && (p.x >= this.arcanoPeek.x);
    }

    /** O botão de espiar acompanha a opacidade do ícone (60% parado, 100% com o mouse em cima) */
    _onMouseOver(event) {
      const r = super._onMouseOver(event);
      if ( this.arcanoPeek ) this.arcanoPeek.alpha = this.icon?.alpha ?? 1;
      if ( this.arcanoTrap ) this.arcanoTrap.alpha = this.icon?.alpha ?? 1;
      return r;
    }

    _onMouseOut(event) {
      const r = super._onMouseOut(event);
      if ( this.arcanoPeek ) this.arcanoPeek.alpha = this.icon?.alpha ?? 0.6;
      if ( this.arcanoTrap ) this.arcanoTrap.alpha = this.icon?.alpha ?? 0.6;
      return r;
    }

    /** @override */
    _onMouseDown(event) {
      const shift = event.shiftKey ?? event.nativeEvent?.shiftKey ?? game.keyboard.isModifierActive("SHIFT");
      // Shift + clique (mestre): quebra a porta / conserta
      if ( (event.button === 0) && game.user.isGM && shift && !this.#onPeek(event) ) {
        event.stopPropagation();
        toggleBroken(this.wall.document);
        return false;
      }
      // Jogador longe demais da porta: não abre, não fecha, não espia
      if ( (event.button === 0) && !canReach(this.wall) ) {
        event.stopPropagation();
        return false;
      }
      // Porta quebrada não fecha
      if ( (event.button === 0) && isBroken(this.wall.document) && !this.#onPeek(event) ) {
        event.stopPropagation();
        ui.notifications.warn(L("Broken.cantClose"));
        return false;
      }
      if ( (event.button === 0) && this.#onPeek(event) ) {
        event.stopPropagation();
        rollPeek(this.wall);
        return false;
      }
      const doc = this.wall.document;
      if ( (event.button === 0) && (doc.ds === CONST.WALL_DOOR_STATES.LOCKED)
        && game.settings.get(MOD, "lockedSoundForAll") && game.user.can("WALL_DOORS")
        && !(game.paused && !game.user.isGM) && !(game.user.isGM && game.keyboard.isModifierActive("ALT")) ) {
        event.stopPropagation();
        broadcastTest(this.wall);
        return false;
      }
      return super._onMouseDown(event);
    }

    /** @override */
    _onRightDown(event) {
      // Shift + clique direito (mestre): liga/desliga o botão de espiar desta porta
      const shift = event.shiftKey ?? event.nativeEvent?.shiftKey ?? game.keyboard.isModifierActive("SHIFT");
      if ( game.user.isGM && shift ) {
        event.stopPropagation();
        const doc = this.wall.document;
        const on = !hasPeek(doc);
        doc.update({[`flags.${MOD}.peek`]: on});
        ui.notifications.info(L(on ? "PeekOn" : "PeekOff"));
        return;
      }
      // Ctrl + clique direito (mestre): alterna porta secreta <-> porta normal
      const ctrl = event.ctrlKey ?? event.nativeEvent?.ctrlKey ?? game.keyboard.isModifierActive("CONTROL");
      if ( game.user.isGM && ctrl ) {
        event.stopPropagation();
        const {DOOR, SECRET} = CONST.WALL_DOOR_TYPES;
        const doc = this.wall.document;
        const secret = doc.door !== SECRET;
        doc.update({door: secret ? SECRET : DOOR});
        ui.notifications.info(L(secret ? "SecretOn" : "SecretOff"));
        return;
      }
      if ( this.#onPeek(event) ) { event.stopPropagation(); return; }
      return super._onRightDown(event);
    }
  };
}

/* -------------------------------------------- */
/*  Espiar                                      */
/* -------------------------------------------- */

/* -------------------------------------------- */
/*  Alcance: jogador precisa estar perto        */
/* -------------------------------------------- */

/** Alcance desta porta em unidades da cena (ft/m). 0 = sem limite. */
function reachFor(doc) {
  const own = doc.getFlag(MOD, "reach");
  if ( (own !== null) && (own !== undefined) && (own !== "") && Number.isFinite(Number(own)) ) return Math.max(Number(own), 0);
  return Math.max(Number(game.settings.get(MOD, "interactionReach")) || 0, 0);
}

/** Distância (em quadrados) da borda do token até o ponto mais próximo da porta */
function edgeDistance(token, wall) {
  const [x0, y0, x1, y1] = wall.document.c;
  const c = token.center;
  const dx = x1 - x0, dy = y1 - y0;
  const len2 = (dx * dx) + (dy * dy) || 1;
  const t = Math.min(Math.max(((c.x - x0) * dx + (c.y - y0) * dy) / len2, 0), 1);
  const px = x0 + (t * dx), py = y0 + (t * dy);
  const size = canvas.dimensions.size;
  const half = Math.min(token.w, token.h) / 2;
  return (Math.hypot(c.x - px, c.y - py) - half) / size;
}

/** Tokens do jogador que contam: os selecionados; se nenhum, todos os dele na cena */
function playerTokens() {
  const own = t => t.isOwner && !t.document.hidden;
  const selected = canvas.tokens.controlled.filter(own);
  return selected.length ? selected : canvas.tokens.placeables.filter(t => t.actor?.isOwner && own(t));
}

/** O mestre sempre alcança. Avisa e devolve false se o jogador está longe demais. */
function canReach(wall, {quiet = false} = {}) {
  if ( game.user.isGM ) return true;
  const reach = reachFor(wall.document);
  if ( !reach ) return true;
  const squares = reach / canvas.dimensions.distance;
  const tokens = playerTokens();
  const ok = tokens.some(t => edgeDistance(t, wall) <= (squares - 0.5) + 0.01);
  if ( !ok && !quiet ) {
    const units = canvas.scene?.grid?.units || canvas.dimensions.units || "ft";
    ui.notifications.warn(tokens.length ? F("Reach.tooFar", {n: reach, u: units}) : L("Reach.noToken"));
  }
  return ok;
}

async function rollPeek(wall) {
  const actors = game.user.isGM
    ? canvas.tokens.controlled.map(t => t.actor).filter(Boolean)
    : [game.user.character ?? canvas.tokens.controlled[0]?.actor].filter(Boolean);
  if ( !actors.length ) return ui.notifications.warn(L(game.user.isGM ? "PeekNoTokenGM" : "PeekNoCharacter"));
  const {dc, seconds} = getPeek(wall.document);
  let best = -Infinity;
  for ( const actor of actors ) {
    const flavor = F("PeekFlavor", {name: actor.name});
    let total;
    if ( typeof actor.rollSkill === "function" && actor.system?.skills?.prc ) {
      const rolls = await actor.rollSkill({skill: "prc"}, {configure: false}, {data: {flavor}});
      total = (Array.isArray(rolls) ? rolls[0] : rolls)?.total;
    } else {
      const roll = await new Roll("1d20").evaluate();
      await roll.toMessage({speaker: ChatMessage.getSpeaker({actor}), flavor});
      total = roll.total;
    }
    if ( Number.isFinite(total) ) best = Math.max(best, total);
  }
  if ( best >= dc ) {
    peekThrough(wall, seconds);
    ui.notifications.info(F("PeekSuccess", {s: seconds}));
  }
  else if ( best > -Infinity ) ui.notifications.info(L("PeekFail"));
}

/**
 * Deixa a visão atravessar a porta por alguns segundos — SÓ neste computador (alteração local, não salva).
 * O Foundry recalcula a visão a partir dos dados da parede (WallDocument#initializeEdge).
 */
function peekThrough(wall, seconds) {
  const doc = wall.document;
  const sight = new Set(["sight"]);
  if ( doc._arcanoPeek ) clearTimeout(doc._arcanoPeek.timer);
  else {
    doc._arcanoPeek = {sight: doc._source.sight};
    doc.updateSource({sight: CONST.EDGE_SENSE_TYPES.NONE});
    doc.initializeEdge({changedTypes: sight});
  }
  doc._arcanoPeek.timer = setTimeout(() => {
    const orig = doc._arcanoPeek?.sight;
    delete doc._arcanoPeek;
    if ( orig === undefined ) return;
    doc.updateSource({sight: orig});
    doc.initializeEdge({changedTypes: sight});
  }, Math.max(1, seconds) * 1000);
}

/* -------------------------------------------- */
/*  Sons                                        */
/* -------------------------------------------- */

function registerSounds() {
  for ( const [set, counts] of Object.entries(SOUND_SETS) ) {
    const entry = {label: `ARCANOHINGESHEXES.Sound.${set}`};
    for ( const [action, n] of Object.entries(counts) ) {
      entry[action] = Array.from({length: n}, (_, i) => `${SFX}/doors/${set}/${action}-${i + 1}.ogg`);
    }
    CONFIG.Wall.doorSounds[soundKey(set)] = entry;
  }
}

/** Toca o som de "tentar abrir" aqui e manda os outros clientes tocarem também. */
function broadcastTest(wall) {
  wall._playDoorSound("test");
  game.socket.emit(`module.${MOD}`, {action: "test", sceneId: wall.scene.id, wallId: wall.id});
}

/* -------------------------------------------- */
/*  Travar tokens quando a armadilha dispara    */
/* -------------------------------------------- */

/** Para o movimento que ESTE cliente está fazendo agora (só quem iniciou pode parar). */
function haltOwnMovement() {
  if ( game.user.isGM ) return;
  for ( const t of Array.from(game.user.movingTokens ?? []) ) {
    try { t.stopMovement(); } catch(err) {}
  }
}

async function lockMovement(trap, scene) {
  if ( trap.lock === "none" ) return;
  game.socket.emit(`module.${MOD}`, {action: "halt", sceneId: scene.id});
  haltOwnMovement();
  if ( trap.lock === "pause" ) return game.togglePause(true, {broadcast: true});
  const until = game.time.serverTime + (trap.lockSeconds * 1000);
  await scene.setFlag(MOD, "lockUntil", until);
}

// Horário do servidor, para a trava durar o mesmo em todos os computadores
const lockRemaining = scene => Math.ceil(((scene?.getFlag(MOD, "lockUntil") ?? 0) - game.time.serverTime) / 1000);

let lastLockWarn = 0;
function onPreMoveToken(token, movement, options) {
  if ( game.user.isGM ) return;
  const secs = lockRemaining(token.parent);
  if ( secs <= 0 ) return;
  if ( Date.now() - lastLockWarn > 1500 ) {
    lastLockWarn = Date.now();
    ui.notifications.warn(F("Locked", {s: secs}));
  }
  return false;
}

function onSocket(data) {
  if ( data?.action === "halt" ) return (canvas.scene?.id === data.sceneId) ? haltOwnMovement() : undefined;
  if ( data?.action !== "test" ) return;
  if ( canvas.scene?.id !== data.sceneId ) return;
  canvas.walls.get(data.wallId)?._playDoorSound("test");
}

/** Parede sem som escolhido: usa o som do tipo de abertura (reprodução igual à do core). */
function patchDoorSound() {
  const Wall = CONFIG.Wall.objectClass;
  const original = Wall.prototype._playDoorSound;
  Wall.prototype._playDoorSound = function(interaction) {
    const type = getType(this.document);
    const key = type ? TYPES[type] : null;
    if ( this.document.doorSound || !key || !this.isDoor ) return original.call(this, interaction);
    let sounds = CONFIG.Wall.doorSounds[key]?.[interaction];
    if ( !sounds ) return original.call(this, interaction);
    if ( !Array.isArray(sounds) ) sounds = [sounds];
    canvas.sounds.playAtPosition(pick(sounds), this.center, this.soundRadius, {
      volume: 1.0, easing: true, walls: false, gmAlways: true,
      muffledEffect: {type: "lowpass", intensity: 5}
    });
  };
}

function playTrapSound(effect) {
  const n = TRAP_EFFECTS[effect].sounds;
  const src = `${SFX}/traps/${effect}-${1 + Math.floor(Math.random() * n)}.ogg`;
  foundry.audio.AudioHelper.play({src, volume: 0.9, autoplay: true, loop: false}, true);
}

/* -------------------------------------------- */
/*  Armadilhas                                  */
/* -------------------------------------------- */

const useVFX = () => game.modules.get("sequencer")?.active && game.modules.get("JB2A_DnD5e")?.active
  && game.settings.get(MOD, "useAnimations");

/* A armadilha usa os documentos da cena, não o que está desenhado na tela:
 * assim ela dispara mesmo com o mestre em outra cena ou em outro andar. */

const gridPx = (scene, units) => units * (scene.grid.size / scene.grid.distance);

const doorCenter = doc => ({x: (doc.c[0] + doc.c[2]) / 2, y: (doc.c[1] + doc.c[3]) / 2});

/** Andares que a armadilha alcança: o de quem abriu; se não der para saber, os da porta. null = todos. */
function trapLevels(doc, userId) {
  const opener = game.users.get(userId);
  if ( opener?.viewedLevel && (opener.viewedScene === doc.parent.id) && doc.includedInLevel(opener.viewedLevel) ) {
    return new Set([opener.viewedLevel]);
  }
  return doc.levels?.size ? doc.levels : null;
}

/** Tokens que a armadilha pode atingir, do mais perto para o mais longe. Tokens ocultos ficam de fora. */
function trapCandidates(doc, center, userId) {
  const levels = trapLevels(doc, userId);
  return doc.parent.tokens
    .filter(t => t.actor && !t.hidden && (!levels || levels.has(t.level)))
    .map(t => {
      const c = t.getCenterPoint();
      return {token: t, half: t.getSize().width / 2, distance: Math.hypot(c.x - center.x, c.y - center.y)};
    })
    .sort((a, b) => a.distance - b.distance);
}

/** Tokens dentro do raio (em pés/unidades da cena) a partir do centro da porta. */
function tokensInRadius(doc, center, radius, userId) {
  const px = gridPx(doc.parent, radius);
  return trapCandidates(doc, center, userId).filter(c => c.distance <= px + c.half).map(c => c.token);
}

/** Alvo do dardo: o token de quem abriu, mais perto da porta; senão o token mais perto. */
function dartTarget(doc, center, userId) {
  const all = trapCandidates(doc, center, userId).map(c => c.token);
  const user = game.users.get(userId);
  return all.find(t => user && !user.isGM && t.actor.testUserPermission(user, "OWNER")) ?? all[0] ?? null;
}

/** Unidade da cena, com "ft" escrito no idioma do módulo */
const sceneUnits = scene => {
  const u = (scene?.grid?.units ?? "").trim();
  return (!u || /^(ft|feet)\.?$/i.test(u)) ? L("Feet") : u;
};

async function rollSave(actor, ability, dc) {
  if ( typeof actor.rollSavingThrow !== "function" ) return null;
  const rolls = await actor.rollSavingThrow({ability, target: dc}, {configure: false});
  const roll = Array.isArray(rolls) ? rolls[0] : rolls;
  return roll ? roll.total >= dc : null;
}

async function applyDamage(actor, value, type) {
  if ( !value ) return;
  if ( typeof actor.applyDamage === "function" ) return actor.applyDamage([{value, type}]);
  const hp = actor.system?.attributes?.hp;
  if ( hp ) return actor.update({"system.attributes.hp.value": Math.max(0, hp.value - value)});
}

async function applyCondition(actor, id) {
  if ( !id || typeof actor.toggleStatusEffect !== "function" ) return;
  try { await actor.toggleStatusEffect(id, {active: true}); } catch(err) { console.warn(`${MOD} |`, err); }
}

/**
 * Nome de um tipo de dano, condição ou atributo. Em inglês e português sai do próprio módulo, para a mensagem
 * não misturar idiomas quando o sistema não está traduzido; nos outros idiomas vale o nome do sistema.
 */
const ownLabel = (group, id, systemLabel) => {
  const key = `${group}.${id}`;
  const own = L(key);
  const ours = LANG_DICT || /^(en|pt)\b/.test(game.i18n.lang);
  if ( (own !== `ARCANOHINGESHEXES.${key}`) && (ours || !systemLabel) ) return own;
  return systemLabel ? game.i18n.localize(systemLabel) : id;
};
const capital = str => str.charAt(0).toLocaleUpperCase() + str.slice(1);
const damageLabel = id => {
  const v = CONFIG.DND5E?.damageTypes?.[id];
  return ownLabel("DamageType", id, v?.label ?? v);
};
const conditionLabel = id => {
  const e = CONFIG.statusEffects?.find(s => s.id === id);
  return ownLabel("Condition", id, e?.name ?? e?.label);
};

function playVFX(doc, effect, center, tokens, radius, speed = 1) {
  if ( !useVFX() || (canvas.scene?.id !== doc.parent.id) ) return;
  const targets = tokens.map(t => t.object).filter(Boolean);
  const v = VFX[effect];
  if ( !v ) return;
  const size = gridPx(doc.parent, radius) * 2;
  const seq = new Sequence();
  const fx = file => {
    const e = seq.effect().file(file);
    return (speed !== 1) ? e.playbackRate(speed) : e;
  };
  if ( v.area ) {
    const e = fx(v.area).atLocation(center).size(size * (v.scale ?? 1));
    if ( v.tint ) e.tint(v.tint);
  }
  for ( const t of targets ) {
    if ( v.arc ) fx(v.arc).atLocation(center).stretchTo(t);
    if ( v.shot ) fx(v.shot).atLocation(center).stretchTo(t);
    if ( v.target ) fx(v.target).atLocation(t).scaleToObject(v.arc ? 2.5 : 1.4);
  }
  if ( v.target && !v.area && !targets.length ) fx(v.target).atLocation(center).size(size);
  seq.play();
}

/** @param {WallDocument|Wall} wall */
async function triggerTrap(wall, userId) {
  const doc = wall.document ?? wall;
  const scene = doc.parent;
  const trap = getTrap(doc);
  const mode = TRAP_EFFECTS[trap.effect].mode;
  const center = doorCenter(doc);
  const typeLabel = damageLabel(trap.type);
  const speaker = {alias: L("TrapSpeaker")};
  const cond = trap.condition ? conditionLabel(trap.condition) : "";

  await lockMovement(trap, scene);
  playTrapSound(trap.effect);
  const dmg = (mode !== "alarm") && trap.damage ? await new Roll(trap.damage).evaluate() : null;
  const lines = [];

  if ( mode === "alarm" ) {
    if ( canvas.scene?.id === scene.id ) try { canvas.ping(center, {style: "alert"}); } catch(err) {}
    const opener = game.users.get(userId)?.name ?? "?";
    await ChatMessage.create({speaker, whisper: ChatMessage.getWhisperRecipients("GM"),
      content: `<strong>${L("TrapTitle.alarm")}</strong><br>${F("AlarmBy", {name: opener})}`});
  }
  else if ( mode === "single" ) {
    const target = dartTarget(doc, center, userId);
    playVFX(doc, trap.effect, center, target ? [target] : [], 5, trap.speed);
    if ( target ) {
      const atk = await new Roll(`1d20 + ${trap.attack}`).evaluate();
      const ac = target.actor.system?.attributes?.ac?.value ?? 10;
      const hit = atk.total >= ac;
      await atk.toMessage({speaker, flavor: F("DartAttack", {name: target.name, ac})});
      if ( hit ) {
        if ( dmg ) await applyDamage(target.actor, dmg.total, trap.type);
        await applyCondition(target.actor, trap.condition);
      }
      lines.push(F(hit ? "DartHit" : "DartMiss", {name: target.name, dmg: dmg?.total ?? 0, type: typeLabel})
        + (hit && cond ? ` — ${cond}` : ""));
    }
    else lines.push(L("NoTargets"));
  }
  else {
    const targets = tokensInRadius(doc, center, trap.radius, userId);
    playVFX(doc, trap.effect, center, targets, trap.radius, trap.speed);
    for ( const t of targets ) {
      const saved = await rollSave(t.actor, trap.save, trap.dc);
      const value = dmg ? (saved ? Math.floor(dmg.total / 2) : dmg.total) : 0;
      if ( value ) await applyDamage(t.actor, value, trap.type);
      if ( !saved ) await applyCondition(t.actor, trap.condition);
      let line = dmg ? F(saved ? "SaveHalf" : "SaveFail", {name: t.name, dmg: value, type: typeLabel})
        : F(saved ? "SaveOk" : "SaveFailNoDmg", {name: t.name});
      if ( !saved && cond ) line += ` — ${cond}`;
      lines.push(line);
    }
    if ( !targets.length ) lines.push(L("NoTargets"));
  }

  if ( mode !== "alarm" ) {
    const title = F(`TrapTitle.${trap.effect}`, {dmg: trap.damage, type: typeLabel, radius: trap.radius, u: sceneUnits(scene)});
    const flavor = `<strong>${title}</strong><br>${lines.join("<br>")}`;
    if ( dmg ) await dmg.toMessage({speaker, flavor});
    else await ChatMessage.create({speaker, content: flavor});
  }

  if ( trap.once ) await doc.update({[`flags.${MOD}.trap.armed`]: false});
}

/* -------------------------------------------- */
/*  Configuração da parede                      */
/* -------------------------------------------- */

const opts = (choices, current) => Object.entries(choices)
  .map(([v, label]) => `<option value="${v}" ${v === current ? "selected" : ""}>${label}</option>`).join("");

function damageTypeChoices() {
  const ids = Object.keys(CONFIG.DND5E?.damageTypes ?? {fire: 1, lightning: 1, piercing: 1, poison: 1, acid: 1, cold: 1, force: 1, thunder: 1});
  return Object.fromEntries(ids.map(k => [k, capital(damageLabel(k))]));
}

function conditionChoices() {
  const list = (CONFIG.statusEffects ?? []).filter(e => e.id && (e.name || e.label));
  const pick = ["poisoned", "prone", "restrained", "unconscious", "blinded", "deafened", "frightened",
    "incapacitated", "paralyzed", "stunned", "grappled", "charmed"];
  const out = {"": L("Trap.noCondition")};
  for ( const id of pick ) {
    const e = list.find(x => x.id === id);
    if ( e ) out[id] = conditionLabel(id);
  }
  return out;
}

function abilityChoices() {
  const src = CONFIG.DND5E?.abilities ?? {str: {}, dex: {}, con: {}, int: {}, wis: {}, cha: {}};
  return Object.fromEntries(Object.entries(src).map(([k, v]) => [k, ownLabel("Ability", k, v.label)]));
}

function injectWallConfig(app, element) {
  const html = element instanceof HTMLElement ? element : element[0];
  const form = app.form ?? html.querySelector("form") ?? html;
  if ( !form || form.querySelector(".arcano-hinges-hexes") ) return;
  const doc = app.document;
  const anchor = form.querySelector('[name="doorSound"]')?.closest(".form-group");
  if ( !anchor ) return;

  const currentType = doc.getFlag(MOD, "type") ?? "";
  const trap = getTrap(doc);
  const peekCfg = getPeek(doc);
  const P = `flags.${MOD}`;

  const tiles = [
    `<button type="button" class="hnh-tile ${currentType ? "" : "active"}" data-type="" data-tooltip="${L("Default")}">
       <span class="hnh-none"><i class="fa-solid fa-ban"></i></span></button>`,
    ...Object.keys(TYPES).map(t => `
      <button type="button" class="hnh-tile ${t === currentType ? "active" : ""}" data-type="${t}" data-tooltip="${L(`Type.${t}`)}">
        <img src="${typeIcon(t, "closed")}" alt=""></button>`)
  ].join("");

  const effects = Object.fromEntries(Object.keys(TRAP_EFFECTS).map(e => [e, L(`TrapEffect.${e}`)]));

  const fieldset = document.createElement("fieldset");
  fieldset.className = "arcano-hinges-hexes";
  fieldset.innerHTML = `
    <legend>${L("Title")}</legend>
    <input type="hidden" name="${P}.type" value="${currentType}">
    <div class="form-group stacked">
      <label>${L("Type.label")} <span class="hnh-current">${currentType ? L(`Type.${currentType}`) : ""}</span></label>
      <div class="hnh-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(44px,1fr));gap:6px;margin:4px 0;min-height:44px;visibility:visible;">${tiles}</div>
      <p class="hint">${L("TypeHint")}</p>
    </div>

    <div class="form-group">
      <label><i class="fa-solid fa-person-walking-arrow-right"></i> ${L("Reach.label")}</label>
      <div class="form-fields">
        <input type="number" min="0" step="5" name="${P}.reach" value="${doc.getFlag(MOD, "reach") ?? ""}" placeholder="${game.settings.get(MOD, "interactionReach")}">
        <span class="units">${sceneUnits(doc.parent)}</span>
      </div>
      <p class="hint">${L("Reach.hint")}</p>
    </div>

    <div class="form-group">
      <label><i class="fa-solid fa-eye"></i> ${L("Peek.label")}</label>
      <input type="checkbox" name="${P}.peek" ${hasPeek(doc) ? "checked" : ""}>
    </div>
    <div class="form-group hnh-peek-body">
      <label>${L("Peek.dc")}</label>
      <div class="form-fields">
        <span>${L("DC")}</span><input type="number" min="1" name="${P}.peekCfg.dc" value="${peekCfg.dc}">
        <span>${L("Peek.for")}</span><input type="number" min="1" name="${P}.peekCfg.seconds" value="${peekCfg.seconds}">
        <span>${L("Peek.seconds")}</span>
      </div>
      <p class="hint">${L("Peek.hint")}</p>
    </div>

    <div class="hnh-trap">
      <div class="form-group">
        <label><i class="fa-solid fa-burst"></i> ${L("Trap.armed")}</label>
        <input type="checkbox" name="${P}.trap.armed" ${trap.armed ? "checked" : ""}>
      </div>
      <div class="hnh-trap-body">
        <div class="form-group">
          <label>${L("Trap.effect")}</label>
          <select name="${P}.trap.effect">${opts(effects, trap.effect)}</select>
        </div>
        <div class="form-group hnh-dmg">
          <label>${L("Trap.damage")}</label>
          <div class="form-fields">
            <input type="text" name="${P}.trap.damage" value="${trap.damage}" placeholder="4d6">
            <select name="${P}.trap.type">${opts(damageTypeChoices(), trap.type)}</select>
          </div>
        </div>
        <div class="form-group hnh-area">
          <label>${L("Trap.radius")}</label>
          <div class="form-fields"><input type="number" min="0" step="5" name="${P}.trap.radius" value="${trap.radius}">
            <span class="units">${sceneUnits(doc.parent)}</span></div>
        </div>
        <div class="form-group hnh-area">
          <label>${L("Trap.save")}</label>
          <div class="form-fields">
            <select name="${P}.trap.save">${opts(abilityChoices(), trap.save)}</select>
            <span>${L("DC")}</span><input type="number" min="1" name="${P}.trap.dc" value="${trap.dc}">
          </div>
        </div>
        <div class="form-group hnh-dart">
          <label>${L("Trap.attack")}</label>
          <div class="form-fields"><span>+</span><input type="number" name="${P}.trap.attack" value="${trap.attack}"></div>
        </div>
        <div class="form-group hnh-cond">
          <label>${L("Trap.condition")}</label>
          <select name="${P}.trap.condition">${opts(conditionChoices(), trap.condition)}</select>
        </div>
        <div class="form-group">
          <label>${L("Trap.once")}</label>
          <input type="checkbox" name="${P}.trap.once" ${trap.once ? "checked" : ""}>
        </div>
        <div class="form-group">
          <label>${L("Trap.gmTriggers")}</label>
          <input type="checkbox" name="${P}.trap.gmTriggers" ${trap.gmTriggers ? "checked" : ""}>
        </div>
        <div class="form-group hnh-dmg">
          <label>${L("Trap.speed")}</label>
          <div class="form-fields">
            <input type="range" min="0.25" max="3" step="0.25" name="${P}.trap.speed" value="${trap.speed}">
            <span class="range-value hnh-speed-val">${trap.speed}×</span>
          </div>
        </div>
        <div class="form-group">
          <label>${L("Trap.lock")}</label>
          <div class="form-fields">
            <select name="${P}.trap.lock">${opts(Object.fromEntries(Object.entries(LOCK_MODES).map(([k, v]) => [k, L(v)])), trap.lock)}</select>
            <input type="number" min="1" step="1" class="hnh-lock-s" name="${P}.trap.lockSeconds" value="${trap.lockSeconds}">
            <span class="units hnh-lock-s">s</span>
          </div>
        </div>
        <p class="hint">${L("Trap.hint")}</p>
      </div>
    </div>

    <div class="form-group">
      <button type="button" class="hnh-apply"><i class="fa-solid fa-layer-group"></i> ${L("ApplySelected")}</button>
    </div>
    <p class="hint hnh-shortcuts"><i class="fa-solid fa-keyboard"></i> ${L("Shortcuts")}</p>

    ${signatureHTML()}`;
  anchor.before(fieldset);

  const $ = sel => fieldset.querySelector(sel);
  const hidden = $(`[name="${P}.type"]`);
  const soundSelect = form.querySelector('[name="doorSound"]');

  // Tipo de porta
  // Os nomes de classe NÃO podem começar com "ad-": bloqueadores de anúncio escondem esses elementos.
  const setType = type => {
    hidden.value = type;
    fieldset.querySelectorAll(".hnh-tile").forEach(b => b.classList.toggle("active", b.dataset.type === type));
    $(".hnh-current").textContent = type ? L(`Type.${type}`) : "";
    if ( type && soundSelect && (TYPES[type] in CONFIG.Wall.doorSounds) ) {
      soundSelect.value = TYPES[type];
      soundSelect.dispatchEvent(new Event("change", {bubbles: true}));
    }
  };
  fieldset.querySelectorAll(".hnh-tile").forEach(btn => btn.addEventListener("click", ev => {
    ev.preventDefault();
    setType(btn.dataset.type);
  }));

  // Armadilha: mostra só os campos do efeito escolhido e preenche os valores iniciais ao trocar
  const armed = $(`[name="${P}.trap.armed"]`);
  const effectSel = $(`[name="${P}.trap.effect"]`);
  const peekBox = $(`[name="${P}.peek"]`);
  const syncTrap = () => {
    $(".hnh-trap-body").hidden = !armed.checked;
    $(".hnh-peek-body").hidden = !peekBox.checked;
    const mode = TRAP_EFFECTS[effectSel.value].mode;
    fieldset.querySelectorAll(".hnh-area").forEach(el => { el.hidden = mode !== "area"; });
    fieldset.querySelectorAll(".hnh-dart").forEach(el => { el.hidden = mode !== "single"; });
    fieldset.querySelectorAll(".hnh-dmg, .hnh-cond").forEach(el => { el.hidden = mode === "alarm"; });
    app.setPosition?.();
  };
  effectSel.addEventListener("change", () => {
    const d = TRAP_EFFECTS[effectSel.value];
    $(`[name="${P}.trap.damage"]`).value = d.damage ?? "";
    $(`[name="${P}.trap.type"]`).value = d.type;
    if ( d.radius ) $(`[name="${P}.trap.radius"]`).value = d.radius;
    if ( d.save ) $(`[name="${P}.trap.save"]`).value = d.save;
    if ( d.dc ) $(`[name="${P}.trap.dc"]`).value = d.dc;
    if ( d.attack ) $(`[name="${P}.trap.attack"]`).value = d.attack;
    $(`[name="${P}.trap.condition"]`).value = d.condition ?? "";
    syncTrap();
  });
  const speed = $(`[name="${P}.trap.speed"]`);
  speed.addEventListener("input", () => { $(".hnh-speed-val").textContent = `${speed.value}×`; });
  const lockSel = $(`[name="${P}.trap.lock"]`);
  const syncLock = () => fieldset.querySelectorAll(".hnh-lock-s").forEach(el => { el.hidden = lockSel.value !== "timed"; });
  lockSel.addEventListener("change", syncLock);
  syncLock();
  peekBox.addEventListener("change", syncTrap);
  armed.addEventListener("change", syncTrap);
  syncTrap();

  // Aplicar tipo e espiar às outras portas selecionadas
  $(".hnh-apply").addEventListener("click", async ev => {
    ev.preventDefault();
    const type = hidden.value || null;
    const peek = $(`[name="${P}.peek"]`).checked;
    const walls = canvas.walls.controlled.filter(w => w.isDoor && (w.id !== doc.id));
    if ( !walls.length ) return ui.notifications.warn(L("NoneSelected"));
    const updates = walls.map(w => ({
      _id: w.id, [`${P}.type`]: type, [`${P}.peek`]: peek,
      ...(type ? {doorSound: TYPES[type]} : {})
    }));
    await canvas.scene.updateEmbeddedDocuments("Wall", updates);
    ui.notifications.info(F("Applied", {n: walls.length}));
  });

  // Mostra/esconde junto com as outras opções de porta
  const doorSelect = form.querySelector('[name="door"]');
  const sync = () => {
    fieldset.hidden = Number(doorSelect?.value ?? 1) === CONST.WALL_DOOR_TYPES.NONE;
    app.setPosition?.();
  };
  doorSelect?.addEventListener("change", sync);
  sync();
}

/* -------------------------------------------- */
/*  Hooks                                       */
/* -------------------------------------------- */

Hooks.once("init", () => {
  game.settings.register(MOD, "language", {
    name: "ARCANOHINGESHEXES.Settings.language.name",
    hint: "ARCANOHINGESHEXES.Settings.language.hint",
    scope: "client", config: true, type: String, default: "auto",
    choices: LANGS, requiresReload: true
  });
  game.settings.register(MOD, "defaultType", {
    name: "ARCANOHINGESHEXES.Settings.defaultType.name",
    hint: "ARCANOHINGESHEXES.Settings.defaultType.hint",
    scope: "world", config: true, type: String, default: "core",
    choices: {core: "ARCANOHINGESHEXES.CoreIcons", ...Object.fromEntries(Object.keys(TYPES).map(t => [t, `ARCANOHINGESHEXES.Type.${t}`]))},
    onChange: () => redrawDoors()
  });
  game.settings.register(MOD, "lockedSoundForAll", {
    name: "ARCANOHINGESHEXES.Settings.lockedSoundForAll.name",
    hint: "ARCANOHINGESHEXES.Settings.lockedSoundForAll.hint",
    scope: "world", config: true, type: Boolean, default: true
  });
  game.settings.register(MOD, "interactionReach", {
    name: "ARCANOHINGESHEXES.Settings.interactionReach.name",
    hint: "ARCANOHINGESHEXES.Settings.interactionReach.hint",
    scope: "world", config: true, type: Number, default: 5,
    range: {min: 0, max: 60, step: 5}
  });
  game.settings.register(MOD, "revealSecretOnOpen", {
    name: "ARCANOHINGESHEXES.Settings.revealSecretOnOpen.name",
    hint: "ARCANOHINGESHEXES.Settings.revealSecretOnOpen.hint",
    scope: "world", config: true, type: Boolean, default: true
  });
  game.settings.register(MOD, "useAnimations", {
    name: "ARCANOHINGESHEXES.Settings.useAnimations.name",
    hint: "ARCANOHINGESHEXES.Settings.useAnimations.hint",
    scope: "world", config: true, type: Boolean, default: true
  });

  // O Foundry pré-carrega tudo que está em controlIcons junto com a cena
  for ( const t of Object.keys(TYPES) ) {
    for ( const k of ["closed", "open", "broken"] ) CONFIG.controlIcons[`arcanoDoors_${t}_${k}`] = typeIcon(t, k);
  }
  CONFIG.controlIcons.arcanoDoors_trap = TRAP_BADGE;
  CONFIG.controlIcons.arcanoDoors_peek = PEEK_ICON;

  registerSounds();
  CONFIG.Canvas.doorControlClass = defineDoorControl();
  patchDoorSound();
});

Hooks.once("i18nInit", () => {
  relabelSettings();
  loadModuleLanguage();
});

/** Copia para o ID atual o que foi salvo com o ID antigo. O dado antigo fica onde está. */
async function migrateOldId() {
  if ( !game.users.activeGM?.isSelf ) return;
  const saved = game.settings.storage.get("world");
  for ( const key of ["defaultType", "lockedSoundForAll", "interactionReach", "revealSecretOnOpen", "useAnimations"] ) {
    const old = saved.find(s => s.key === `${OLD_ID}.${key}`);
    if ( old && !saved.some(s => s.key === `${MOD}.${key}`) ) await game.settings.set(MOD, key, old.value);
  }
  let total = 0;
  for ( const scene of game.scenes ) {
    const updates = scene.walls.filter(w => w.flags[OLD_ID] && !w.flags[MOD])
      .map(w => {
        const data = foundry.utils.deepClone(w.flags[OLD_ID]);
        if ( !data.broken ) delete data.broken; // "false" avisaria os outros módulos de um conserto que não houve
        return {_id: w.id, flags: {[MOD]: data}};
      });
    if ( !updates.length ) continue;
    await scene.updateEmbeddedDocuments("Wall", updates, {noHook: true});
    total += updates.length;
  }
  if ( !total ) return;
  console.log(`${MOD} | ${total} portas copiadas do ID antigo (${OLD_ID})`);
  redrawDoors();
}

Hooks.once("ready", () => {
  game.socket.on(`module.${MOD}`, onSocket);
  game.modules.get(MOD).api = {TYPES, TRAP_EFFECTS, getType, getTrap, iconFor, triggerTrap, rollPeek};
  migrateOldId().catch(err => console.error(`${MOD} |`, err));
});

Hooks.on("renderWallConfig", injectWallConfig);
Hooks.on("preMoveToken", onPreMoveToken);
Hooks.on("preUpdateWall", onPreUpdateWall);
Hooks.on("renderSettingsConfig", injectSettingsSignature);

Hooks.on("updateWall", (doc, changed, options, userId) => {
  // Redesenha o ícone quando os dados do módulo mudam (o core só redesenha em "door"/"ds")
  if ( foundry.utils.hasProperty(changed, `flags.${MOD}`) ) doc.object?.doorControl?.draw();

  // Armadilha: dispara quando a porta abre — roda uma vez só, no cliente do mestre ativo
  if ( changed.ds !== CONST.WALL_DOOR_STATES.OPEN ) return;
  if ( !game.users.activeGM?.isSelf ) return;

  // Porta secreta aberta = descoberta: vira porta normal e o ícone aparece para os jogadores
  if ( (doc.door === CONST.WALL_DOOR_TYPES.SECRET) && game.settings.get(MOD, "revealSecretOnOpen") ) {
    doc.update({door: CONST.WALL_DOOR_TYPES.DOOR});
  }

  const trap = getTrap(doc);
  if ( !trap.armed ) return;
  const opener = game.users.get(userId);
  if ( opener?.isGM && !trap.gmTriggers ) return;
  triggerTrap(doc, userId);
});

function redrawDoors() {
  if ( !canvas.ready ) return;
  for ( const w of canvas.walls.placeables ) w.doorControl?.draw();
}
