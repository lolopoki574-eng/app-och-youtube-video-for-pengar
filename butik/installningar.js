// Allt du behöver ändra i butiken finns här.
const BUTIK = {
  namn: 'Pips flaskor',
  pris: 249,            // kronor. Kontrollera att det täcker inköp, frakt, avgifter och moms.
  frakt: 49,            // kronor per order
  foretag: '',          // ditt namn eller företagsnamn
  orgnr: '',
  adress: '',
  epost: '',            // adressen kunderna mejlar
  // Klistra in en betallänk per flaska (från t.ex. Stripe Payment Links).
  // Tom länk = knappen visar "Kommer snart".
  betallank: { chick: '', frog: '', pig: '', elephant: '', lion: '', cow: '', cat: '', sheep: '' }
};
