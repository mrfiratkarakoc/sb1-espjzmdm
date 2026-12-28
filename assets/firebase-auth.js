// Firebase Authentication ile Google girişi
(async function () {
  const SDK = "https://www.gstatic.com/firebasejs/13.5.1";

  const bar = document.createElement("div");
  bar.style.cssText =
    "display:flex;gap:12px;align-items:center;justify-content:flex-end;padding:10px 20px;font-family:Arial,sans-serif";
  const label = document.createElement("span");
  const button = document.createElement("button");
  button.className = "btn btn-outline-primary";
  button.disabled = true;
  button.textContent = "Google ile giriş yap";
  bar.append(label, button);
  document.body.prepend(bar);

  try {
    const [{ initializeApp }, auth] = await Promise.all([
      import(`${SDK}/firebase-app.js`),
      import(`${SDK}/firebase-auth.js`),
    ]);
    const config = await (await fetch("/auth/config")).json();
    const firebaseAuth = auth.getAuth(initializeApp(config));

    async function sync(user) {
      const before = await (await fetch("/auth/session")).json();
      let uid = null;

      if (user) {
        const response = await fetch("/auth/session", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ idToken: await user.getIdToken() }),
        });
        if (!response.ok) throw new Error("Sunucu oturumu açılamadı");
        uid = user.uid;
      } else {
        await fetch("/auth/session", { method: "DELETE" });
      }

      // Kullanıcı değiştiyse sayfayı yeni kimlikle yeniden yükle
      if (before.uid !== uid) {
        window.location.reload();
        return;
      }

      label.textContent = user ? user.email : "Dosyalarınız için giriş yapın";
      button.textContent = user ? "Çıkış yap" : "Google ile giriş yap";
      button.disabled = false;
    }

    function fail(error) {
      console.error(error);
      label.textContent = `Giriş hatası: ${error.code || error.message}`;
      button.disabled = false;
    }

    // Jeton yenilendiğinde de çalışır (yaklaşık saatte bir)
    auth.onIdTokenChanged(firebaseAuth, (user) => sync(user).catch(fail));

    button.addEventListener("click", () => {
      const action = firebaseAuth.currentUser
        ? auth.signOut(firebaseAuth)
        : auth.signInWithPopup(firebaseAuth, new auth.GoogleAuthProvider());
      action.catch(fail);
    });
  } catch (error) {
    console.error(error);
    label.textContent = "Firebase yüklenemedi";
  }
})();
