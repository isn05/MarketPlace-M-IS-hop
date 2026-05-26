"""
Management command : python manage.py seed_listings
- Cree 3 vendeurs de demonstration
- Telecharge des photos depuis picsum.photos
- Insere 18 annonces variees avec 2-3 photos chacune
"""
import os
import urllib.request
import io
import random
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.conf import settings
from accounts.models import User
from listings.models import Listing, ListingImage


SELLERS = [
    {"username": "karim_vend", "first_name": "Karim",   "last_name": "Benali",    "email": "karim@demo.ma",   "city": "Casablanca", "phone": "0661234567"},
    {"username": "sara_shop",  "first_name": "Sara",    "last_name": "El Idrissi","email": "sara@demo.ma",    "city": "Rabat",      "phone": "0677654321"},
    {"username": "youssef_dz", "first_name": "Youssef", "last_name": "Chraibi",   "email": "youssef@demo.ma", "city": "Marrakech",  "phone": "0655555555"},
]

LISTINGS_DATA = [
    {
        "title": "iPhone 14 Pro Max 256 Go - Noir Spatial",
        "description": "iPhone 14 Pro Max en excellent etat. Utilise 8 mois, toujours sous garantie Apple. Livre avec cable USB-C, chargeur et boite d'origine. Pas de rayures, pas de chocs.",
        "price": "8500.00", "category": "electronique", "city": "Casablanca", "seller_idx": 0,
        "images": ["https://picsum.photos/seed/iphone1/800/600", "https://picsum.photos/seed/iphone2/800/600"],
    },
    {
        "title": "Samsung Galaxy S23 Ultra - 512 Go",
        "description": "Samsung S23 Ultra couleur creme, 512 Go, stylet S Pen inclus. Ecran parfait, batterie excellente. Vendu avec coque et chargeur rapide 45W d'origine.",
        "price": "7200.00", "category": "electronique", "city": "Rabat", "seller_idx": 1,
        "images": ["https://picsum.photos/seed/samsung1/800/600", "https://picsum.photos/seed/samsung2/800/600"],
    },
    {
        "title": "MacBook Pro 14 pouces M2 Pro - 16 Go RAM",
        "description": "MacBook Pro 14 pouces, puce M2 Pro, 16 Go RAM, 512 Go SSD. Achete il y a 6 mois, encore sous garantie. Chargeur MagSafe 96W inclus. Vendu car changement professionnel.",
        "price": "16500.00", "category": "informatique", "city": "Casablanca", "seller_idx": 0,
        "images": ["https://picsum.photos/seed/macbook1/800/600", "https://picsum.photos/seed/macbook2/800/600", "https://picsum.photos/seed/macbook3/800/600"],
    },
    {
        "title": "Casque Sony WH-1000XM5 - Reduction de bruit",
        "description": "Casque Bluetooth Sony WH-1000XM5, annulation de bruit active. Autonomie 30h. Parfait etat, achete il y a 4 mois. Livre dans son etui d'origine.",
        "price": "2200.00", "category": "electronique", "city": "Marrakech", "seller_idx": 2,
        "images": ["https://picsum.photos/seed/casque1/800/600", "https://picsum.photos/seed/casque2/800/600"],
    },
    {
        "title": "TV Samsung QLED 55 pouces 4K - 2023",
        "description": "Television Samsung QLED 55 pouces 4K, modele 2023. Smart TV, WiFi, Netflix/YouTube integres. Image magnifique. Raison vente : demenagement.",
        "price": "5800.00", "category": "electronique", "city": "Casablanca", "seller_idx": 0,
        "images": ["https://picsum.photos/seed/tv1/800/600", "https://picsum.photos/seed/tv2/800/600"],
    },
    {
        "title": "Dell XPS 15 - Intel i7 - RTX 3050",
        "description": "Laptop Dell XPS 15, Intel Core i7-12700H, 32 Go RAM DDR5, 1 To SSD NVMe, RTX 3050 Ti. Ideal gaming et creation. Livre avec sac de transport.",
        "price": "12000.00", "category": "informatique", "city": "Rabat", "seller_idx": 1,
        "images": ["https://picsum.photos/seed/dell1/800/600", "https://picsum.photos/seed/dell2/800/600"],
    },
    {
        "title": "iPad Pro 12.9 pouces M2 - 256 Go + Apple Pencil",
        "description": "iPad Pro 12.9 pouces puce M2, WiFi, 256 Go. Livre avec Apple Pencil 2e generation et clavier Magic Keyboard. Etat impeccable, 3 mois d'utilisation.",
        "price": "9800.00", "category": "informatique", "city": "Marrakech", "seller_idx": 2,
        "images": ["https://picsum.photos/seed/ipad1/800/600", "https://picsum.photos/seed/ipad2/800/600"],
    },
    {
        "title": "Dacia Logan 2020 - 90 000 km - Essence",
        "description": "Dacia Logan 1.0 SCe 65 ch, essence, 90 000 km. Premiere main, carnet d'entretien complet chez Dacia. Climatisation, Bluetooth, vitres electriques.",
        "price": "68000.00", "category": "vehicules", "city": "Casablanca", "seller_idx": 0,
        "images": ["https://picsum.photos/seed/dacia1/800/600", "https://picsum.photos/seed/dacia2/800/600", "https://picsum.photos/seed/dacia3/800/600"],
    },
    {
        "title": "Velo electrique Decathlon - 27 vitesses",
        "description": "Velo electrique Decathlon Riverside 500E. Autonomie 60 km, batterie amovible, assistance electrique 5 niveaux. Freins hydrauliques Shimano. Tres peu utilise.",
        "price": "4500.00", "category": "vehicules", "city": "Rabat", "seller_idx": 1,
        "images": ["https://picsum.photos/seed/velo1/800/600", "https://picsum.photos/seed/velo2/800/600"],
    },
    {
        "title": "Canape d'angle convertible - Gris anthracite",
        "description": "Canape d'angle convertible en tissu gris anthracite, avec coffre de rangement. Dimensions : 280x180 cm. Tres confortable, 2 ans d'utilisation. Vendu cause demenagement.",
        "price": "3200.00", "category": "meubles", "city": "Casablanca", "seller_idx": 2,
        "images": ["https://picsum.photos/seed/canape1/800/600", "https://picsum.photos/seed/canape2/800/600"],
    },
    {
        "title": "Bureau en bois massif - Style industriel",
        "description": "Bureau en bois massif avec pieds en metal noir, style industriel. 140x70 cm, tres solide. Parfait pour teletravail. Bon etat, quelques micro-egratignures.",
        "price": "1800.00", "category": "meubles", "city": "Marrakech", "seller_idx": 0,
        "images": ["https://picsum.photos/seed/bureau1/800/600", "https://picsum.photos/seed/bureau2/800/600"],
    },
    {
        "title": "Djellaba homme - Tissu premium - Taille L",
        "description": "Djellaba homme en tissu premium, couleur bleu marine avec broderies dorees. Taille L. Portee une seule fois pour une occasion. Parfait etat.",
        "price": "650.00", "category": "vetements", "city": "Marrakech", "seller_idx": 2,
        "images": ["https://picsum.photos/seed/djellaba1/800/600", "https://picsum.photos/seed/djellaba2/800/600"],
    },
    {
        "title": "Sac a main femme en cuir - Marron camel",
        "description": "Sac a main femme en cuir veritable, couleur marron camel. Grandes dimensions, nombreuses poches. Tres bon etat general, marque italienne.",
        "price": "1200.00", "category": "vetements", "city": "Casablanca", "seller_idx": 1,
        "images": ["https://picsum.photos/seed/sac1/800/600", "https://picsum.photos/seed/sac2/800/600"],
    },
    {
        "title": "Tapis de course Technogym - Professionnel",
        "description": "Tapis de course Technogym Run Now 700, moteur 3.5 CV, vitesse jusqu'a 20 km/h, inclinaison electrique 0-12%. Ecran tactile couleur. Tres peu utilise.",
        "price": "7500.00", "category": "sport", "city": "Rabat", "seller_idx": 1,
        "images": ["https://picsum.photos/seed/tapis1/800/600", "https://picsum.photos/seed/tapis2/800/600"],
    },
    {
        "title": "Kit musculation complet - Halteres + Barre",
        "description": "Kit musculation complet : barre olympique 2m20, 80 kg de disques (2x20kg, 4x10kg, 4x5kg), 2 halteres reglables. Ideal home gym. Parfait etat.",
        "price": "2800.00", "category": "sport", "city": "Casablanca", "seller_idx": 0,
        "images": ["https://picsum.photos/seed/muscu1/800/600", "https://picsum.photos/seed/muscu2/800/600"],
    },
    {
        "title": "Machine a cafe Nespresso Vertuo - Titane",
        "description": "Machine a cafe Nespresso Vertuo Next, couleur titane. Prepare cafes, lungo, cappuccino. Livre avec 50 capsules assorties. Parfait etat, 6 mois d'utilisation.",
        "price": "850.00", "category": "maison", "city": "Marrakech", "seller_idx": 2,
        "images": ["https://picsum.photos/seed/nespresso1/800/600", "https://picsum.photos/seed/nespresso2/800/600"],
    },
    {
        "title": "Collection Harry Potter - 7 tomes en francais",
        "description": "Collection complete Harry Potter, 7 tomes en francais, edition poche. Excellent etat, peu lus. Vendu ensemble uniquement. Ideal cadeau.",
        "price": "420.00", "category": "livres", "city": "Rabat", "seller_idx": 1,
        "images": ["https://picsum.photos/seed/hp1/800/600", "https://picsum.photos/seed/hp2/800/600"],
    },
    {
        "title": "Lot 12 livres programmation Python Django JS",
        "description": "Lot de 12 livres de programmation : Python, Django, JavaScript, React, SQL, Git... Editions O'Reilly et Eyrolles. Ideal pour autodidacte ou etudiant. Tres bon etat.",
        "price": "950.00", "category": "livres", "city": "Casablanca", "seller_idx": 0,
        "images": ["https://picsum.photos/seed/livres1/800/600", "https://picsum.photos/seed/livres2/800/600"],
    },
]


def download_image(url, timeout=15):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception:
        return None


def make_colored_jpeg(color_hex="#6C63FF"):
    """Genere un JPEG 800x600 uni avec PIL."""
    try:
        from PIL import Image
        r = int(color_hex[1:3], 16)
        g = int(color_hex[3:5], 16)
        b = int(color_hex[5:7], 16)
        img = Image.new("RGB", (800, 600), (r, g, b))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        return buf.getvalue()
    except Exception:
        return None


PALETTE = ["#6C63FF", "#FF6584", "#43C59E", "#F7971E", "#2196F3",
           "#9C27B0", "#FF5722", "#009688", "#795548", "#607D8B"]


class Command(BaseCommand):
    help = "Peuple la base avec des annonces de demonstration"

    def handle(self, *args, **options):
        self.stdout.write("\n--- Demarrage du seeding ---\n")

        # 1. Creer les vendeurs
        sellers = []
        for s in SELLERS:
            user, created = User.objects.get_or_create(
                username=s["username"],
                defaults={
                    "first_name": s["first_name"],
                    "last_name":  s["last_name"],
                    "email":      s["email"],
                    "city":       s["city"],
                    "phone":      s["phone"],
                    "role":       "seller",
                    "is_active":  True,
                }
            )
            if created:
                user.set_password("Demo1234!")
                user.save()
                self.stdout.write(f"  [CREE]   Vendeur : {user.username}  (mdp: Demo1234!)")
            else:
                self.stdout.write(f"  [EXISTE] Vendeur : {user.username}")
            sellers.append(user)

        self.stdout.write("")

        # 2. Dossier media
        listings_media = os.path.join(settings.MEDIA_ROOT, "listings")
        os.makedirs(listings_media, exist_ok=True)

        created_count = 0
        skipped_count = 0
        color_idx = 0

        for data in LISTINGS_DATA:
            seller = sellers[data["seller_idx"]]

            if Listing.objects.filter(title=data["title"], seller=seller).exists():
                self.stdout.write(f"  [SKIP]   {data['title'][:55]}")
                skipped_count += 1
                continue

            listing = Listing.objects.create(
                seller=seller,
                title=data["title"],
                description=data["description"],
                price=data["price"],
                category=data["category"],
                city=data["city"],
                is_sold=False,
            )

            img_ok = 0
            for idx, img_url in enumerate(data["images"]):
                raw = download_image(img_url)
                if not raw:
                    raw = make_colored_jpeg(PALETTE[color_idx % len(PALETTE)])
                    color_idx += 1

                if raw:
                    filename = f"listing_{listing.id}_{idx + 1}.jpg"
                    li = ListingImage(listing=listing, order=idx)
                    li.image.save(filename, ContentFile(raw), save=True)
                    img_ok += 1

            self.stdout.write(
                f"  [OK]     {data['title'][:55]}  "
                f"| {img_ok} photo(s) | {data['price']} DH"
            )
            created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"\n--- Termine : {created_count} annonce(s) creee(s), "
            f"{skipped_count} ignoree(s) ---\n"
        ))
        self.stdout.write(
            "Comptes vendeurs (mot de passe : Demo1234!) :\n"
            "  karim_vend\n"
            "  sara_shop\n"
            "  youssef_dz\n"
        )
