/* Civics 128 Field Prep settings. Never put secret API keys here. */
window.CIVICS_CONFIG = {
  siteName: "Civics 128 Field Prep",
  price: 7,
  provider: "stripe",
  stripe: {
    checkoutUrl: "https://buy.stripe.com/bJe3cw5oGgzDds82zRcIE04",
    productId: "prod_Vu6i6qzpTAGaTd",
    priceId: "price_1UsIUqIOhZqXcXBdUCxjefw7",
    paymentLinkId: "plink_1UsIUuIOhZqXcXBdp3HVvWWC"
  },
  // 2025 Naturalization Civics Test rules (USCIS).
  standard: { asked: 20, pass: 12, failWrong: 9, pool: 128 },
  special6520: { asked: 10, pass: 6, failWrong: 5, pool: 20 },
  diagnostic: 10,
  cutoff: "2025-10-20"
};
