// Passkeys: the browser and the authenticator do the cryptography.
async function post(url, body) {
  const r = await fetch(url, { method: "POST", body: JSON.stringify(body),
    headers: { "Content-Type": "application/json" } });
  if (!r.ok) throw new Error(url + " answered " + r.status);
  return r.json();
}
async function addPasskey() {
  const json = await post("/passkeys/register/options", {});
  const options = PublicKeyCredential.parseCreationOptionsFromJSON(json);
  const credential = await navigator.credentials.create(
    { publicKey: options });
  await post("/passkeys/register", credential.toJSON());
  document.title = "passkey saved";
}
async function usePasskey() {
  const json = await post("/passkeys/login/options", {});
  const options = PublicKeyCredential.parseRequestOptionsFromJSON(json);
  const credential = await navigator.credentials.get(
    { publicKey: options });
  await post("/passkeys/login", credential.toJSON());
  location.href = "/";
}
document.getElementById("passkey")?.addEventListener("click", usePasskey);
document.getElementById("add-passkey")
  ?.addEventListener("click", addPasskey);
