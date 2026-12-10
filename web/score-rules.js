/* Client-side scoring for the key-free self-assessment.
   Same level rules as the first-screen score. No network. No user text enters this file's functions
   except as numbers the page already mapped (0 / 0.5 / 1) plus the pledge flag. */
(function (root) {
  function levelOf(s, pledged) {
    if (s.l1 === null || s.l2 === null) return null;
    if (s.l1 === 0) return '—';
    var lv;
    if (s.l2 === 1) lv = 'L2';
    else if (s.l2 === 0.5 || s.l1 === 0.5) lv = 'L1+'; // partial evidence below L2
    else lv = 'L1';
    if (lv === 'L2' && !pledged) lv = 'L1+*'; // honesty downgrade
    return lv;
  }
  function choiceToAnswers(choice) {
    if (choice === 'none') return { l1: 0, l2: 0 };
    if (choice === 'l1') return { l1: 1, l2: 0 };
    if (choice === 'partial') return { l1: 1, l2: 0.5 };
    if (choice === 'l2') return { l1: 1, l2: 1 };
    return null;
  }
  function pointsLabel(v) {
    if (v === 1) return 'Yes (1)';
    if (v === 0.5) return 'Partially (0.5)';
    if (v === 0) return 'No (0)';
    return 'unanswered';
  }
  function explainScore(s, pledged) {
    var lv = levelOf(s, pledged);
    var why;
    if (s.l1 === null || s.l2 === null) why = 'Unanswered, so there is no level yet.';
    else if (s.l1 === 0) why = 'L1 is No (0), so the level is — (no evidence, no level).';
    else if (s.l2 === 1 && pledged) why = 'L2 is Yes (1) and the evidence pledge is signed, so the level is L2.';
    else if (s.l2 === 1 && !pledged) why = 'L2 is Yes (1), but the evidence pledge is not signed, so L2 is downgraded to L1+*.';
    else if (s.l2 === 0.5 || s.l1 === 0.5) why = 'A Partial (0.5) is present and L2 is not a full Yes, so the level is L1+.';
    else why = 'L1 is Yes (1) and L2 is No (0), so the level is L1.';
    return {
      level: lv,
      how: 'L1 ' + pointsLabel(s.l1) + ' · L2 ' + pointsLabel(s.l2) + '. ' + why + ' L3 is never awarded on a self-report.'
    };
  }
  var api = { levelOf: levelOf, choiceToAnswers: choiceToAnswers, explainScore: explainScore, pointsLabel: pointsLabel };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.SocScore = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
