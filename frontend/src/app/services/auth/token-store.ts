const ID_TOKEN_KEY = 'auth:id_token';
const SUB_KEY = 'auth:sub';

let _idToken: string | null = null;
let _sub: string | null = null;

const storage = ((): Storage | null => {
  try {
    if (typeof window === 'undefined' || !window.localStorage) return null;
    return window.localStorage;
  } catch {
    return null;
  }
})();

function readFromStorage(): void {
  if (!storage) return;
  if (_idToken === null) _idToken = storage.getItem(ID_TOKEN_KEY);
  if (_sub === null) _sub = storage.getItem(SUB_KEY);
}

export const tokenStore = {
  getIdToken: () => {
    if (_idToken === null) readFromStorage();
    return _idToken;
  },
  getSub: () => {
    if (_sub === null) readFromStorage();
    return _sub;
  },
  setTokens: (idToken: string, sub: string) => {
    _idToken = idToken;
    _sub = sub;
    storage?.setItem(ID_TOKEN_KEY, idToken);
    storage?.setItem(SUB_KEY, sub);
  },
  setIdToken: (idToken: string) => {
    _idToken = idToken;
    storage?.setItem(ID_TOKEN_KEY, idToken);
  },
  clearTokens: () => {
    _idToken = null;
    _sub = null;
    storage?.removeItem(ID_TOKEN_KEY);
    storage?.removeItem(SUB_KEY);
  },
};
