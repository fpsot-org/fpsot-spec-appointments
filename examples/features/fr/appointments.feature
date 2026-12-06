# language: fr
# SPDX-License-Identifier: Community-Spec-1.0
# Scénarios de la spécification FPSOT sur les rendez-vous (APT-102), sur les fichiers synthétiques
# de examples/. Chaque scénario indique ses dates, ses fuseaux horaires, ses états et ses numéros,
# et la version anglaise contient les mêmes étapes avec les mêmes valeurs entre guillemets (TST-032).
Fonctionnalité: Prendre, servir et consigner les rendez-vous et les visites sans rendez-vous

  @APT-037 @APT-038 @APT-071 @APT-075
  Scénario: Un rendez-vous de type passeport lié à une demande est reporté et rappelé
    Étant donné le type de service "passport-in-person" sous le profil "ca-federal" sans retenue de plage horaire
    Et la demande dont le numéro de référence est "4TQ8-RM2X-B"
    Quand la personne réserve "2026-11-24T10:00:00" dans le fuseau horaire "America/Toronto"
    Alors le rendez-vous a le numéro "K7WD-3NP0-R" et l’instant "2026-11-24T15:00:00Z"
    Et son exportation de calendrier a la séquence "0" et le statut "confirmed"
    Quand la personne reporte au "2026-11-26T14:00:00" le "2026-11-18T16:00:00Z"
    Alors le premier rendez-vous est "rescheduled" et le nouveau le "replaces" avec le même numéro "K7WD-3NP0-R"
    Et la nouvelle exportation garde l’UID "7c1e5a2f-9b4d-4e8a-b3f6-2d9c0a7e5b14" avec la séquence "1"
    Et un rappel part par "sms" le "2026-11-24T19:00:00Z", qui nomme le point de service et l’heure, et non le programme

  @APT-020 @APT-027 @APT-028
  Scénario: Un point de service québécois à l’est du 63e méridien garde son heure quand l’heure change ailleurs
    Étant donné le point de service "point-de-service-exemple-basse-cote-nord" dans le fuseau horaire "America/Blanc-Sablon"
    Quand la personne réserve le "2026-10-20T13:00:00Z" pour le "2026-11-03T10:00:00" en français
    Alors le rendez-vous a l’instant "2026-11-03T14:00:00Z" sous la version "2026f"
    Quand le service passe de la version "2026e" à la version "2026f" le "2026-10-28T12:00:00Z"
    Alors la revalidation trouve le rendez-vous "unchanged"

  @APT-032 @APT-081
  Scénario: Un seul rendez-vous prend à la fois un agent, une salle sans marche et un interprète
    Étant donné le type de service "entrevue-exemple" et les accommodements "interpretation-lsq" et "step-free-room"
    Quand le personnel réserve par "telephone" pour le "2026-11-19T10:00:00" dans le fuseau horaire "America/Toronto"
    Alors le rendez-vous "MZ6C-1T8R-7" prend "agent-entrevue-1", "salle-a" et "interprete-lsq" en une seule étape
    Et le rendez-vous "PB3N-7K00-4" à la même heure prend "agent-entrevue-2" et "salle-b"

  @APT-050 @APT-051 @APT-053 @APT-055
  Scénario: Des billets sans rendez-vous passent par l’appel, le rappel, la priorité, le transfert et le service
    Étant donné les files d’attente "B" et "P" du point de service "example-service-centre-maple" le "2026-11-20"
    Quand le billet "B042" de la catégorie prioritaire "accommodation" est appelé au guichet "2" avant "B041"
    Alors l’appel consigne la règle "priority-accommodation"
    Et le billet "B041" est appelé deux fois au guichet "3", servi, puis transféré au billet "P012"
    Et le billet "B043" est appelé "3" fois et passe à "no-show"

  @APT-060 @APT-061 @APT-063 @APT-066
  Scénario: Une ouverture planifiée tire un ordre aléatoire à l’heure d’ouverture et admet avec des jetons signés
    Étant donné la règle d’équité publiée le "2026-10-26T14:00:00Z" et une préfile qui ouvre le "2026-11-02T12:30:00Z"
    Quand l’ouverture a lieu le "2026-11-02T08:00:00" dans le fuseau horaire "America/Toronto"
    Alors les quatre entrées de la préfile reçoivent des positions aléatoires, et les suivantes s’ajoutent dans l’ordre d’arrivée
    Et chaque jeton d’admission expire après "PT30M" et ne contient aucun renseignement personnel
    Et la personne en position "1" réserve "T5RX-2G9M-2" pour le "2026-12-08T09:00:00"

  @APT-095 @APT-075
  Scénario: L’organisme annule deux rendez-vous et offre une nouvelle réservation avant la nouvelle demande
    Étant donné les rendez-vous "D4KW-8N2Q-Q" et "V7F1-RJ6C-M" du "2026-11-27"
    Quand le personnel les annule pour le motif "staff-absence" le "2026-11-26T15:00:00Z"
    Alors chaque personne reçoit un avis et une offre qui met de côté une plage horaire jusqu’au "2026-11-28T23:00:00Z"
    Et les exportations de calendrier annulent avec le statut "cancelled" et la séquence "1"
    Quand la première personne accepte le "2026-11-26T18:10:00Z"
    Alors le nouveau rendez-vous garde le numéro "D4KW-8N2Q-Q", a la séquence "2" et ne compte aucune modification

  @APT-041 @APT-042 @APT-043 @APT-044 @APT-045
  Scénario: Une non-présentation est consignée par le personnel, facturée selon la politique du profil, puis levée
    Étant donné le type de service "examen-pratique-exemple" avec la politique "road-test-no-show-fee" du profil "ca-qc"
    Et un rappel dont l’état de livraison est "failed" le "2026-11-15T14:00:00Z"
    Quand le personnel consigne le rendez-vous "W8C3-HZ10-B" en "no-show" le "2026-11-17T15:05:00Z"
    Alors les frais s’appliquent avec un avis et la date limite d’excuse "2026-12-17"
    Quand la personne donne une raison et que le personnel lève la non-présentation le "2026-11-21T15:00:00Z"
    Alors le rendez-vous est "cancelled-by-person" et les frais sont retirés pour "reasonable-excuse"

  @APT-027 @APT-028 @APT-075
  Scénario: Un rendez-vous à Winnipeg change d’instant quand le Manitoba cesse de changer l’heure
    Étant donné le point de service "example-service-centre-winnipeg" dans le fuseau horaire "America/Winnipeg"
    Et le rendez-vous "N3HQ-6W2T-H" pour le "2026-11-20T10:00:00" pris sous la version "2026d" avec l’instant "2026-11-20T16:00:00Z"
    Quand le service passe de la version "2026d" à la version "2026f" le "2026-10-28T14:00:00Z"
    Alors le rendez-vous garde son heure locale et prend l’instant "2026-11-20T15:00:00Z", avec le résultat "instant-changed"
    Et la personne reçoit un avis "time-change", les ressources sont vérifiées de nouveau, et l’exportation de calendrier prend la séquence "1"
