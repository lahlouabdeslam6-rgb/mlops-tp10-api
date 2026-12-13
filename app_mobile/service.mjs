export async function verifier(base, cle, transaction, { timeout = 5000, fetcher = fetch } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const response = await fetcher(base.replace(/\/+$/, '') + '/v1/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-API-Key': cle },
      body: JSON.stringify(transaction),
      signal: controller.signal,
    });
    if (response.status === 401) return { erreur: 'Application non autorisée.' };
    if (response.status === 422) return { erreur: 'Données saisies invalides.' };
    if (response.status === 429) return { erreur: 'Trop de demandes. Réessayez dans une minute.' };
    if (!response.ok) return { erreur: 'Service momentanément indisponible.' };
    const result = await response.json();
    if (typeof result.probabilite !== 'number' || result.probabilite < 0 || result.probabilite > 1 ||
        typeof result.fraude !== 'boolean' || typeof result.version_modele !== 'string' ||
        !/^[0-9a-f]{8}$/.test(result.id_requete)) {
      return { erreur: 'Le service a renvoyé une réponse inattendue.' };
    }
    return result;
  } catch (error) {
    return { erreur: controller.signal.aborted ? 'Le service ne répond pas. Réessayez.' : 'Pas de connexion au service.' };
  } finally {
    clearTimeout(timer);
  }
}
