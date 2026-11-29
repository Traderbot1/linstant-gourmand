// ─────────────────────────────────────────────────────────────
//  Réglages du site — modifier ici les coordonnées et les catégories.
//  Un champ vide ('') masque automatiquement le bouton correspondant.
// ─────────────────────────────────────────────────────────────
export const CONTACT = {
  chef: 'Jihene Chaieb',
  email: 'contact.linstantgourmand@gmail.com',
  phone: '+33 6 59 15 00 66',
  whatsapp: '33659150066', // format international, sans + ni espaces
  instagram: 'https://www.instagram.com/l_instant_gourmand9',
  instagramHandle: '@l_instant_gourmand9',
  facebook: 'https://www.facebook.com/LInstantGourmand99',
  facebookHandle: '@LInstantGourmand99',
  city: 'La Garenne-Colombes',
  postalCode: '92250',
  region: 'Hauts-de-Seine',
  pickup: 'Retrait à l’atelier de La Garenne-Colombes',
  hours: 'Lundi au samedi · 9h – 19h',
  minDelayHours: 48,
  // Délais affichés sur le site
  delay: '48 h minimum selon la prestation',
  delayLong: 'Gâteaux personnalisés et commandes importantes : idéalement 5 à 7 jours',
};

// Les sections du menu « Créations » : chacune a sa page /creations/<id>/.
// `tags` (facultatif) = sous-filtres affichés sur la page de la section.
export const CATEGORIES = [
  {
    id: 'gateaux',
    title: 'Gâteaux',
    short: 'Anniversaires, enfants, fêtes & sur-mesure',
    text: 'Des pièces uniques imaginées autour de votre histoire : prénom, âge, thème, couleurs, parfum. Pour un gâteau personnalisé, prévoyez idéalement 5 à 7 jours.',
    tags: ['Anniversaire', 'Enfants', 'Naissance', 'Amour', 'Fêtes'],
  },
  {
    id: 'bento',
    title: 'Bento cakes',
    short: 'Le petit format qui fait son effet',
    text: 'De petits gâteaux pour deux à quatre personnes : finition velours, message personnalisé, toute la douceur en format cadeau.',
  },
  {
    id: 'trompe-loeil',
    title: 'Trompe-l’œil',
    short: 'Les signatures de la maison',
    text: 'L’illusion parfaite : des entremets qui ressemblent à s’y méprendre à une cacahuète ou à un grain de café.',
  },
  {
    id: 'tunisiennes',
    title: 'Douceurs tunisiennes',
    short: 'Mignardises, verrines, Ramadan & Aïd',
    text: 'L’héritage tunisien sublimé par la rigueur de la pâtisserie française : pistache, miel d’oranger, croquant et fondant à la fois. Également en coffrets à offrir.',
    tags: ['Mignardises', 'Ramadan & Aïd', 'Verrines', 'Gâteaux & tartes', 'Coffret'],
  },
  {
    id: 'sale',
    title: 'Salé',
    short: 'Plateaux, buffets & box',
    text: 'Fricassés, wraps, mini burgers, plateaux, box et buffets : une généreuse parenthèse méditerranéenne pour vos brunchs, apéritifs et événements.',
    tags: ['Plateaux', 'Buffets', 'Box & coffrets', 'Apéritif'],
  },
  {
    id: 'jus',
    title: 'Jus',
    short: 'Jus frais maison',
    text: 'Jus frais maison, en carafe ou au verre, pour accompagner vos tables de fête, brunchs et événements.',
  },
];

export const OCCASIONS = [
  { value: 'Mariage', sub: 'Pièce montée, coffrets cadeaux' },
  { value: 'Anniversaire', sub: 'Gâteau d’anniversaire, mignardises' },
  { value: 'Ramadan / Eid', sub: 'Pâtisseries traditionnelles, coffrets' },
  { value: 'Baptême / Communion', sub: 'Mignardises, pièce centrale' },
  { value: 'Événement professionnel', sub: 'Brunch, séminaire, cadeau client' },
  { value: 'Pour le plaisir', sub: 'Une envie de gourmandise' },
];

// Nos parfums (affichés en bas de la page Gâteaux et proposés dans le formulaire de commande)
export const FLAVORS = {
  intro: 'Parce que chaque gourmandise mérite une saveur à son image, L’instant Gourmand vous propose une sélection de parfums généreux et délicats pour sublimer vos gâteaux personnalisés.',
  groups: [
    {
      title: 'Fraîcheur & fruité',
      icon: 'berry',
      items: [
        ['Vanille & fruits rouges', 'une délicate crème vanillée associée à un mélange de fruits rouges.'],
        ['Fraise & vanille', 'une alliance douce et fruitée, pleine de fraîcheur.'],
        ['Pistache & framboise', 'la douceur de la pistache associée à la fraîcheur de la framboise.'],
      ],
    },
    {
      title: 'Chocolat & gourmandise',
      icon: 'cocoa',
      items: [
        ['Tout chocolat', 'un gâteau intensément chocolaté pour les amateurs de cacao.'],
        ['Chocolat & praliné', 'une association généreuse de chocolat et de praliné.'],
        ['Chocolat & noisette', 'une alliance douce et croquante aux notes de noisette.'],
        ['Chocolat & caramel', 'une combinaison fondante et délicieusement gourmande.'],
      ],
    },
    {
      title: 'Saveurs raffinées',
      icon: 'nut',
      items: [
        ['Pistache', 'une saveur délicate et parfumée.'],
        ['Praliné noisette', 'une gourmandise aux notes torréfiées.'],
        ['Vanille & caramel beurre salé', 'une association douce et légèrement caramélisée.'],
      ],
    },
  ],
  special: 'Vous avez une association de saveurs en tête ? N’hésitez pas à nous en faire part ! Nous étudierons ensemble les possibilités pour créer un gâteau qui vous ressemble.',
  note: 'Les parfums proposés peuvent varier selon les créations et les disponibilités.',
};

// Foire aux questions (page /faq/ et page Commander). Les réponses peuvent contenir des liens.
export const FAQ_GROUPS = [
  { id: 'commande', title: 'Commander', text: 'Délais, devis et confirmation.' },
  { id: 'creations', title: 'Nos créations', text: 'Personnalisation, parfums, salé, allergies.' },
  { id: 'pratique', title: 'Infos pratiques', text: 'Adresse et retrait.' },
];
export const FAQ = [
  {
    group: 'commande',
    q: 'Comment passer une commande ?',
    a: 'Pour passer commande, il vous suffit de nous <a class="link-line" href="/contact/">contacter</a> via le <a class="link-line" href="/commander/">formulaire du site</a> ou par WhatsApp. Présentez-nous votre projet, la date de votre événement, le nombre de personnes et vos envies. Nous vous accompagnerons dans la réalisation de votre création gourmande.',
  },
  {
    group: 'commande',
    q: 'Combien de temps à l’avance faut-il commander ?',
    a: 'Nous vous conseillons de réserver votre création au minimum 5 à 7 jours à l’avance. Pour les gâteaux personnalisés et les commandes importantes, un délai supplémentaire peut être nécessaire. Les commandes sont acceptées selon nos disponibilités.',
  },
  {
    group: 'creations',
    q: 'Proposez-vous des gâteaux personnalisés ?',
    a: 'Oui ! Chaque gâteau est imaginé selon vos envies et le thème de votre événement : anniversaire, naissance, mariage, baptême ou toute autre occasion spéciale. Nous étudions ensemble votre projet afin de créer un gâteau unique.',
  },
  {
    group: 'creations',
    q: 'Peut-on choisir le parfum et la décoration du gâteau ?',
    a: 'Bien sûr ! Vous pouvez choisir parmi nos différents <a class="link-line" href="/creations/gateaux/#nos-parfums">parfums</a> et nous faire part de vos inspirations pour la décoration. Chaque création est réalisée avec soin, en tenant compte de vos préférences et de la faisabilité du projet.',
  },
  {
    group: 'creations',
    q: 'Proposez-vous des buffets salés ?',
    a: 'Oui, L’instant Gourmand réalise également des <a class="link-line" href="/creations/sale/">buffets salés</a> pour vos événements privés ou professionnels. Nous proposons différentes gourmandises salées adaptées à vos envies et au nombre de convives.',
  },
  {
    group: 'pratique',
    q: 'Où se situe L’instant Gourmand ?',
    a: 'Nous sommes situés à La Garenne-Colombes et proposons nos créations sur commande dans les environs, selon les modalités convenues lors de la réservation.',
  },
  {
    group: 'pratique',
    q: 'Comment récupérer ma commande ?',
    a: 'Les modalités et horaires de retrait sont définis ensemble au moment de la commande. Toutes les informations vous seront communiquées lors de la confirmation.',
  },
  {
    group: 'commande',
    q: 'Comment obtenir un devis ?',
    a: 'Pour recevoir un devis personnalisé, contactez-nous en précisant le type de prestation souhaitée, la date, le nombre de personnes et vos inspirations. Nous vous répondrons dans les meilleurs délais.',
  },
  {
    group: 'commande',
    q: 'Faut-il verser un acompte pour confirmer une commande ?',
    a: 'Les modalités de réservation et de paiement vous seront précisées lors de l’établissement du devis. La commande est confirmée après validation des conditions convenues ensemble.',
  },
  {
    group: 'creations',
    q: 'Prenez-vous en compte les allergies et les intolérances alimentaires ?',
    a: 'Merci de nous signaler toute allergie ou intolérance dès votre demande de devis. Nous vous informerons des possibilités et des précautions que nous pouvons prendre selon la préparation souhaitée.',
  },
];

// Avis clients (textes fidèles aux messages reçus ; noms abrégés pour la discrétion).
// `featured` : affiché en grand. `source` : facebook | whatsapp | instagram.
export const TESTIMONIALS = [
  {
    text: 'Je voulais vous remercier pour le gâteau ! On a beaucoup aimé le mélange du chocolat et de la framboise, vraiment réussi. Le gâteau est gourmand et pas trop sucré. La texture est également très agréable. Une belle découverte que je recommande sans hésiter !',
    author: 'Une cliente',
    source: 'whatsapp',
    featured: true,
  },
  { text: 'Meilleurs gâteaux à Paris. Luxe, délice et gourmandise. Merci beaucoup. Je recommande sans hésitation !', author: 'Wassim C.', source: 'facebook' },
  { text: 'Des produits excellents, savoureux et de grande qualité ! Un vrai régal à chaque bouchée. Je recommande vivement.', author: 'Badii B.', source: 'facebook' },
  { text: 'Un grand merci pour ce magnifique gâteau ! Bravo pour ce superbe travail, le gâteau était aussi beau que délicieux. Encore merci pour cette belle réalisation.', author: 'Nina K.', source: 'instagram' },
  { text: 'J’ai commandé un fraisier pour l’anniversaire d’une copine et il était frais et délicieux ! Je recommanderai à coup sûr ! Encore merci pour votre amabilité.', author: 'Wajdi B.', source: 'facebook' },
  { text: 'C’était vraiment très bon ! Merci beaucoup, ça nous a rajouté la touche sucrée de la soirée.', author: 'Un client', source: 'whatsapp' },
  { text: 'Merci, nos invités ont bien apprécié le salé et le gâteau, yatik saha !', author: 'Une cliente', source: 'whatsapp' },
  { text: 'Ahla Jihen, c’est très bon, yatik sahha. Tout le monde s’est régalé.', author: 'Une cliente', source: 'whatsapp' },
  { text: 'Les deux sont très bons. Merci. Et la citronnade comme j’aime !', author: 'Une cliente', source: 'whatsapp' },
  { text: 'Bravo pour le salé, un délice !', author: 'Une cliente', source: 'whatsapp' },
];

// Page Événements. `photos` : noms de photos (public/img) affichées dans la galerie.
export const EVENTS = {
  types: [
    ['Mariages & fiançailles', 'Pièce maîtresse, mignardises et buffets pour un jour unique.'],
    ['Anniversaires', 'Un gâteau à l’image de la personne fêtée, du premier au centième.'],
    ['Baptêmes & naissances', 'Douceurs délicates, couleurs tendres et tables d’accueil soignées.'],
    ['Ramadan & Aïd', 'Pâtisseries traditionnelles, coffrets et plateaux pour la rupture du jeûne.'],
    ['Événements professionnels', 'Séminaires, lancements, cadeaux clients : buffets et coffrets à votre image.'],
    ['Brunchs & réceptions', 'Salé, sucré et jus frais pour recevoir avec générosité.'],
  ],
  offer: [
    ['Le gâteau signature', 'Imaginé pour votre thème, dans le parfum de votre choix.', '/creations/gateaux/'],
    ['Les buffets salés', 'Plateaux, box et bouchées adaptés au nombre de convives.', '/creations/sale/'],
    ['Les douceurs tunisiennes', 'Mignardises, verrines et coffrets à offrir à vos invités.', '/creations/tunisiennes/'],
    ['Les jus frais', 'En carafe ou au verre, pour accompagner la fête.', '/creations/jus/'],
  ],
  // Vitrine en haut de page : tables complètes (gâteau, salé, jus)
  hero: [
    ['event-anniversaire-mohamed', 'Anniversaire de Mohamed', 'Gâteau village, bouchées salées et wraps'],
    ['event-bienvenue-amir', 'Bienvenue Amir', 'Gâteau toile de Jouy, verrines, mini burgers et feuilletés'],
    ['event-anniversaire-pat-patrouille', 'Anniversaire Pat’ Patrouille', 'Gâteau à thème, fricassés, pizzas et jus maison'],
  ],
  // Galerie par événement : la première photo est mise en avant
  stories: [
    {
      title: 'Pique-nique au parc',
      text: 'Une table de printemps au bord de l’eau : verrines, feuilletés, cake chocolat, cupcakes de Pâques et jus frais en bouteille.',
      tags: ['Sucré', 'Salé', 'Jus frais'],
      photos: [
        ['event-pique-nique-table', 'Table de pique-nique avec jus frais, bouchées et cake'],
        ['event-pique-nique-parc', 'Buffet dressé au parc'],
        ['event-pique-nique-verrines', 'Verrines aux fruits rouges et au chocolat'],
        ['event-pique-nique-feuilletes', 'Feuilletés à la pistache'],
        ['event-pique-nique-cake', 'Cake au chocolat croustillant'],
        ['event-cupcakes-paques', 'Cupcakes de Pâques'],
      ],
    },
    {
      title: 'Mariage champêtre',
      text: 'Un mariage en plein air sur une longue table de bois : gâteau des mariés, plateaux de bouchées salées et mignardises.',
      tags: ['Gâteau', 'Salé', 'Mignardises'],
      photos: [
        ['event-mariage-champetre', 'Gâteau des mariés et mignardises'],
        ['event-longue-table', 'Longue table de réception'],
        ['event-plateau-bouchees', 'Plateau de bouchées salées'],
        ['event-carres-dores', 'Carrés salés sur plateau doré'],
      ],
    },
    {
      title: 'Réception élégante',
      text: 'Des présentoirs en escalier pour une réception chic : éclairs salés, tartelettes, cornets et bouchées croustillantes.',
      tags: ['Salé', 'Présentation'],
      photos: [
        ['event-presentoir-sale', 'Présentoir d’éclairs et tartelettes salés'],
        ['event-presentoir-bouchees', 'Présentoir de bouchées et verrines'],
      ],
    },
  ],
};
