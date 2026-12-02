const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const { handleLogin } = require('./login');

describe('handleLogin', () => {
  it('rejects missing, blank, and non-string credentials without sending a request', async (t) => {
    let requests = 0;
    t.mock.method(globalThis, 'fetch', () => { requests++; });

    for (const [email, password] of [
      ['', 'password'], ['  ', 'password'], [null, 'password'],
      [123, 'password'], ['user@example.com', ''], ['user@example.com', '  '],
      ['user@example.com', undefined], ['user@example.com', {}]
    ]) {
      await assert.rejects(handleLogin(email, password), { message: 'Email and password are required' });
    }
    assert.equal(requests, 0);
  });

  it('rejects malformed email addresses without sending a request', async (t) => {
    let requests = 0;
    t.mock.method(globalThis, 'fetch', () => { requests++; });

    for (const email of ['user', 'user@', '@example.com', 'user@localhost', 'user name@example.com']) {
      await assert.rejects(handleLogin(email, 'password'), { message: 'Enter a valid email address' });
    }
    assert.equal(requests, 0);
  });

  it('submits a trimmed email and preserves the password on success', async (t) => {
    const user = { id: 1, email: 'user@example.com' };
    const saved = {};
    t.mock.method(globalThis, 'fetch', async (url, options) => {
      assert.equal(url, '/api/auth/login');
      assert.equal(options.method, 'POST');
      assert.deepEqual(options.headers, { 'Content-Type': 'application/json' });
      assert.deepEqual(JSON.parse(options.body), { email: 'user@example.com', password: ' pass ' });
      return { ok: true, json: async () => ({ token: 'test-token', user }) };
    });
    const originalStorage = Object.getOwnPropertyDescriptor(globalThis, 'localStorage');
    Object.defineProperty(globalThis, 'localStorage', {
      configurable: true,
      value: { setItem: (key, value) => { saved[key] = value; } }
    });
    t.after(() => {
      if (originalStorage) Object.defineProperty(globalThis, 'localStorage', originalStorage);
      else delete globalThis.localStorage;
    });

    assert.deepEqual(await handleLogin(' user@example.com ', ' pass '), user);
    assert.deepEqual(saved, { authToken: 'test-token', user: JSON.stringify(user) });
  });

  it('preserves server error handling for valid inputs', async (t) => {
    t.mock.method(globalThis, 'fetch', async () => ({
      ok: false,
      json: async () => ({ message: 'Invalid credentials' })
    }));

    await assert.rejects(handleLogin('user@example.com', 'password'), { message: 'Invalid credentials' });
  });
});
