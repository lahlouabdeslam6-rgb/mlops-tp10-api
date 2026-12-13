import assert from 'node:assert/strict';
import { verifier } from './service.mjs';

const reference = {montant:1800, anciennete:30, freq_24h:4, nuit:1};
const url = process.env.API_URL || 'http://127.0.0.1:8000';
const key = process.env.API_KEY;
assert.ok(key, 'Charger la clé de démonstration côté terminal.');
const result = await verifier(url, key, reference);
assert.equal(result.probabilite, 0.8899);
assert.equal(result.fraude, true);
console.log(JSON.stringify(result));
