const fallbackRandomPart = () =>
  Math.random().toString(36).slice(2, 10);

const uuidFromRandomValues = (cryptoRef: Crypto) => {
  const bytes = new Uint8Array(16);
  cryptoRef.getRandomValues(bytes);
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = Array.from(bytes, (byte) => byte.toString(16).padStart(2, '0'));
  return [
    hex.slice(0, 4).join(''),
    hex.slice(4, 6).join(''),
    hex.slice(6, 8).join(''),
    hex.slice(8, 10).join(''),
    hex.slice(10, 16).join('')
  ].join('-');
};

export const createClientId = (prefix?: string) => {
  const cryptoRef = globalThis.crypto;
  let id: string;

  if (typeof cryptoRef?.randomUUID === 'function') {
    id = cryptoRef.randomUUID();
  } else if (typeof cryptoRef?.getRandomValues === 'function') {
    id = uuidFromRandomValues(cryptoRef);
  } else {
    id = `${Date.now().toString(36)}-${fallbackRandomPart()}-${fallbackRandomPart()}`;
  }

  return prefix ? `${prefix}-${id}` : id;
};

export const installCryptoRandomUUIDPolyfill = () => {
  const cryptoRef = globalThis.crypto as (Crypto & { randomUUID?: () => string }) | undefined;
  if (!cryptoRef || typeof cryptoRef.randomUUID === 'function' || typeof cryptoRef.getRandomValues !== 'function') {
    return;
  }

  const randomUUID = () => uuidFromRandomValues(cryptoRef);
  try {
    Object.defineProperty(cryptoRef, 'randomUUID', {
      value: randomUUID,
      configurable: true
    });
  } catch {
    try {
      (cryptoRef as any).randomUUID = randomUUID;
    } catch {
      // Some browser implementations may expose a non-extensible crypto object.
    }
  }
};
