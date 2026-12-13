import assert from 'node:assert/strict';
import test from 'node:test';
import { verifier } from './service.mjs';

const url = 'http://127.0.0.1:8000';
const expected = { fraude: true, probabilite: 0.8899, version_modele: '1.0.0', id_requete: '1020bcaf' };

test('contrat de prédiction', async () => {
  const result = await verifier(url, 'demo', { montant: 1800 }, {
    fetcher: async (address, options) => {
      assert.equal(address, url + '/v1/predict');
      assert.equal(options.headers['X-API-Key'], 'demo');
      assert.equal(JSON.parse(options.body).montant, 1800);
      return new Response(JSON.stringify(expected));
    },
  });
  assert.deepEqual(result, expected);
});

for (const [code, message] of [
  [401, 'Application non autorisée.'], [422, 'Données saisies invalides.'],
  [429, 'Trop de demandes. Réessayez dans une minute.'],
]) {
  test('réponse ' + code, async () => {
    assert.equal((await verifier(url, 'demo', {}, {
      fetcher: async () => new Response(null, { status: code }),
    })).erreur, message);
  });
}

test('service inaccessible', async () => {
  const result = await verifier(url, 'demo', {}, { fetcher: async () => { throw new TypeError('offline'); } });
  assert.equal(result.erreur, 'Pas de connexion au service.');
});

test('délai d’expiration', async () => {
  const result = await verifier(url, 'demo', {}, {
    timeout: 20,
    fetcher: async (_, { signal }) => new Promise((_, reject) =>
      signal.addEventListener('abort', () => reject(signal.reason), { once: true })),
  });
  assert.equal(result.erreur, 'Le service ne répond pas. Réessayez.');
});
