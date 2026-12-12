// OPTIONNEL – Cloud Functions (nécessite le plan Blaze de Firebase).
// Déploiement : firebase init functions  puis  firebase deploy --only functions
const { onDocumentCreated, onDocumentWritten } = require("firebase-functions/v2/firestore");
const { initializeApp } = require("firebase-admin/app");
const { getFirestore } = require("firebase-admin/firestore");
const { getMessaging } = require("firebase-admin/messaging");

initializeApp();

// 1) Félicite le joueur après chaque partie gagnée
exports.onGameSaved = onDocumentCreated("users/{uid}/games/{gameId}", async (event) => {
  const game = event.data && event.data.data();
  if (!game || !(game.score > 0)) return;

  const userSnap = await getFirestore().doc(`users/${event.params.uid}`).get();
  const token = userSnap.get("fcmToken");
  if (!token) return;

  await getMessaging().send({
    token,
    notification: {
      title: "Bravo ! 🎉",
      body: `+${game.score} points à « ${game.gameName} »`,
    },
    android: { notification: { channelId: "game_channel" } },
  });
});

// 2) Prévient tout le monde quand un nouveau joueur prend la 1re place
exports.onNewLeader = onDocumentWritten("leaderboard/{uid}", async (event) => {
  const after = event.data.after.data();
  if (!after) return;

  const db = getFirestore();
  const top = await db.collection("leaderboard").orderBy("totalPoints", "desc").limit(1).get();
  if (top.empty || top.docs[0].id !== event.params.uid || !(after.totalPoints > 0)) return;

  const metaRef = db.doc("meta/leader");
  const meta = await metaRef.get();
  if (meta.exists && meta.get("uid") === event.params.uid) return; // déjà 1er

  await metaRef.set({ uid: event.params.uid });
  await getMessaging().send({
    topic: "all_players",
    notification: {
      title: "Nouveau leader ! 🏆",
      body: `${after.displayName} prend la 1re place avec ${after.totalPoints} points`,
    },
    android: { notification: { channelId: "game_channel" } },
  });
});
