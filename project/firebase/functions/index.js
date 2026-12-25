"use strict";

/**
 * Cloud Functions (v2) - Membre 6
 *
 * Compatibles avec le Backend M4 (FastAPI + Firebase Admin SDK) :
 *
 *   users/{uid}               -> total_points, displayName, fcmToken
 *   users/{uid}/games/{id}    -> points, game_name, game_id, target_id,
 *                                attempts, is_success, played_at
 *   meta/leader               -> dernier leader notifié (géré ici)
 *
 * Fonctions :
 *   - onGameSaved : notification FCM au joueur quand une partie lui rapporte
 *                   des points.
 *   - onNewLeader : notification au topic "all_players" quand un nouveau joueur
 *                   prend la tête du classement.
 */

const {
  onDocumentCreated,
  onDocumentUpdated,
} = require("firebase-functions/v2/firestore");
const { setGlobalOptions } = require("firebase-functions/v2");
const logger = require("firebase-functions/logger");
const { initializeApp } = require("firebase-admin/app");
const { getFirestore, FieldValue } = require("firebase-admin/firestore");
const { getMessaging } = require("firebase-admin/messaging");

initializeApp();
setGlobalOptions({ maxInstances: 10 });

const db = getFirestore();

const ALL_PLAYERS_TOPIC = "all_players";
// Même identifiant de canal que NotificationService (Flutter).
const ANDROID_CHANNEL_ID = "scores_channel";

// Codes d'erreur FCM qui signifient « ce token ne sert plus ».
const STALE_TOKEN_ERRORS = new Set([
  "messaging/registration-token-not-registered",
  "messaging/invalid-registration-token",
]);

/** Convertit une valeur Firestore en nombre fini (sinon 0). */
function toPoints(value) {
  const n = Number(value);
  return Number.isFinite(n) ? n : 0;
}

/** Chaîne non vide, sinon la valeur de repli. */
function nonEmptyString(value, fallback) {
  return typeof value === "string" && value.trim() !== ""
    ? value.trim()
    : fallback;
}

/** Supprime users/{uid}.fcmToken si c'est toujours le token qui a échoué. */
async function clearStaleToken(uid, token) {
  const ref = db.collection("users").doc(uid);
  await db.runTransaction(async (tx) => {
    const snap = await tx.get(ref);
    if (snap.exists && snap.get("fcmToken") === token) {
      tx.update(ref, { fcmToken: FieldValue.delete() });
    }
  });
}

// =============================================================================
//  A. Partie enregistrée par le Backend -> notification au joueur
// =============================================================================
exports.onGameSaved = onDocumentCreated(
  "users/{uid}/games/{recordId}",
  async (event) => {
    const snap = event.data;
    if (!snap) {
      logger.warn("onGameSaved: évènement sans données.");
      return;
    }

    const { uid, recordId } = event.params;
    const game = snap.data() || {};

    // Notification uniquement si la partie a rapporté des points.
    const points = toPoints(game.points);
    if (points <= 0) {
      logger.debug("onGameSaved: aucun point, pas de notification.", {
        uid,
        recordId,
      });
      return;
    }

    const userSnap = await db.collection("users").doc(uid).get();
    if (!userSnap.exists) {
      logger.warn("onGameSaved: utilisateur introuvable.", { uid });
      return;
    }

    const token = userSnap.get("fcmToken");
    if (typeof token !== "string" || token.trim() === "") {
      logger.info("onGameSaved: pas de fcmToken, notification ignorée.", {
        uid,
      });
      return;
    }

    const gameName = nonEmptyString(game.game_name, "ce jeu");

    try {
      await getMessaging().send({
        token,
        notification: {
          title: "Bravo ! 🎉",
          body: `+${points} points sur ${gameName} !`,
        },
        data: {
          type: "game_points",
          points: String(points),
          game_name: gameName,
          game_id: String(game.game_id ?? ""),
          record_id: recordId,
        },
        android: {
          priority: "high",
          notification: { channelId: ANDROID_CHANNEL_ID },
        },
      });
      logger.info("onGameSaved: notification envoyée.", { uid, recordId });
    } catch (err) {
      if (STALE_TOKEN_ERRORS.has(err && err.code)) {
        logger.warn("onGameSaved: token FCM périmé, suppression.", { uid });
        try {
          await clearStaleToken(uid, token);
        } catch (cleanupErr) {
          logger.error("onGameSaved: échec du nettoyage du token.", cleanupErr);
        }
      } else {
        logger.error("onGameSaved: échec de l'envoi FCM.", err);
      }
    }
  }
);

// =============================================================================
//  B. Total de points modifié -> nouveau leader ? -> notification au topic
// =============================================================================
exports.onNewLeader = onDocumentUpdated("users/{uid}", async (event) => {
  const change = event.data;
  if (!change || !change.before || !change.after) {
    logger.warn("onNewLeader: évènement sans données.");
    return;
  }

  const before = change.before.data() || {};
  const after = change.after.data() || {};

  // Sortie immédiate si total_points n'a pas changé (ex : mise à jour de
  // displayName ou fcmToken) : évite les lectures inutiles et toute boucle.
  if (toPoints(before.total_points) === toPoints(after.total_points)) {
    return;
  }

  const metaRef = db.collection("meta").doc("leader");
  const topQuery = db
    .collection("users")
    .orderBy("total_points", "desc")
    .limit(1);

  // La transaction garantit qu'un seul déclenchement notifie un même
  // changement de leader, même si plusieurs mises à jour arrivent ensemble.
  const newLeader = await db.runTransaction(async (tx) => {
    const topSnap = await tx.get(topQuery);
    if (topSnap.empty) return null;

    const top = topSnap.docs[0];
    const topPoints = toPoints(top.get("total_points"));
    if (topPoints <= 0) return null; // personne n'a encore de points

    const metaSnap = await tx.get(metaRef);
    const lastUid = metaSnap.exists ? metaSnap.get("uid") : null;

    // Même leader qu'avant : rien à annoncer.
    if (lastUid === top.id) return null;

    // Égalité : le leader précédent garde sa place tant qu'il n'est pas dépassé.
    if (typeof lastUid === "string" && lastUid !== "") {
      const lastSnap = await tx.get(db.collection("users").doc(lastUid));
      if (lastSnap.exists && toPoints(lastSnap.get("total_points")) >= topPoints) {
        return null;
      }
    }

    const name = nonEmptyString(top.get("displayName"), "Un joueur");
    tx.set(metaRef, {
      uid: top.id,
      display_name: name,
      total_points: topPoints,
      updated_at: FieldValue.serverTimestamp(),
    });

    return {
      uid: top.id,
      name,
      points: topPoints,
      hadPreviousLeader: typeof lastUid === "string" && lastUid !== "",
    };
  });

  if (!newLeader) return;

  try {
    await getMessaging().send({
      topic: ALL_PLAYERS_TOPIC,
      notification: {
        title: "Nouveau leader 🏆",
        body: newLeader.hadPreviousLeader
          ? `${newLeader.name} prend la tête du classement avec ${newLeader.points} points !`
          : `${newLeader.name} ouvre le classement avec ${newLeader.points} points !`,
      },
      data: {
        type: "new_leader",
        leader_uid: newLeader.uid,
        total_points: String(newLeader.points),
      },
      android: {
        priority: "high",
        notification: { channelId: ANDROID_CHANNEL_ID },
      },
    });
    logger.info("onNewLeader: nouveau leader annoncé.", {
      uid: newLeader.uid,
      points: newLeader.points,
    });
  } catch (err) {
    logger.error("onNewLeader: échec de l'envoi FCM.", err);
  }
});
