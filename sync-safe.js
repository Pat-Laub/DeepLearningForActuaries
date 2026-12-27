// Windows only: retry Quarto's file operations while Dropbox/OneDrive/antivirus holds a file.
// Ships as an "engine" because Quarto imports those in-process; it never claims a document.

const BUSY_MS = 30000; // EBUSY: definitely locked
const PERM_MS = 5000; // EPERM: maybe locked, maybe a real permission problem
const NOTICE_MS = 3000;

const cell = new Int32Array(new SharedArrayBuffer(4));
const sleepSync = (ms) => Atomics.wait(cell, 0, 0, ms);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function patch() {
  const original = { ...Deno };
  const logFile = Deno.env.get("QUARTO_SYNC_SAFE_LOG");
  const log = (line) => logFile && original.writeTextFileSync(logFile, line + "\n", { append: true });

  const isDir = (p) => {
    try {
      return original.statSync(p).isDirectory;
    } catch {
      return false;
    }
  };

  // returns ms to wait, or throws if the error isn't worth retrying
  const nextDelay = (err, name, args, state) => {
    const limit = { EBUSY: BUSY_MS, ENOTEMPTY: PERM_MS, EPERM: PERM_MS, EACCES: PERM_MS }[err?.code];
    const waited = performance.now() - state.start;
    // Windows never renames onto an existing directory
    const hopeless = name.startsWith("rename") && err?.code !== "EBUSY" && isDir(args[1]);
    if (!limit || hopeless || waited > limit) {
      if (state.tries) log(`GAVEUP ${name} ${err?.code} ${Math.round(waited)}ms ${args[0]}`);
      throw err;
    }
    if (waited > NOTICE_MS && !state.told) {
      state.told = true;
      console.error(`Waiting for another program (Dropbox?) to finish with ${args[0]}`);
    }
    state.code = err.code;
    return Math.min(10 * 2 ** state.tries++, 250);
  };
  const goneAlready = (err, name, state) =>
    state.tries > 0 && name.startsWith("remove") && err instanceof Deno.errors.NotFound;
  const done = (name, args, state) => {
    if (state.tries) {
      log(`RESCUED ${name} ${state.code} ${Math.round(performance.now() - state.start)}ms ${args[0]}`);
    }
  };

  for (const name of ["renameSync", "removeSync", "copyFileSync", "writeTextFileSync", "writeFileSync", "mkdirSync"]) {
    Deno[name] = (...args) => {
      const state = { start: performance.now(), tries: 0 };
      while (true) {
        try {
          const result = original[name](...args);
          done(name, args, state);
          return result;
        } catch (err) {
          if (goneAlready(err, name, state)) return done(name, args, state);
          sleepSync(nextDelay(err, name, args, state));
        }
      }
    };
  }
  for (const name of ["rename", "remove", "copyFile", "writeTextFile", "writeFile", "mkdir"]) {
    Deno[name] = async (...args) => {
      const state = { start: performance.now(), tries: 0 };
      while (true) {
        try {
          const result = await original[name](...args);
          done(name, args, state);
          return result;
        } catch (err) {
          if (goneAlready(err, name, state)) return done(name, args, state);
          await sleep(nextDelay(err, name, args, state));
        }
      }
    };
  }
}

const key = Symbol.for("quarto-sync-safe");
if (Deno.build.os === "windows" && !globalThis[key]) {
  globalThis[key] = true;
  patch();
}

export default {
  name: "sync-safe",
  defaultExt: ".qmd",
  defaultYaml: () => [],
  defaultContent: () => [],
  validExtensions: () => [],
  claimsFile: () => false,
  claimsLanguage: () => false,
  canFreeze: false,
  generatesFigures: false,
  launch: () => {
    throw new Error("sync-safe is not a real engine; remove `engine: sync-safe`.");
  },
};
