"""Replace iPhone Pro galleries with verified high-quality color-lineup images."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0010"
down_revision = "20261217_0009"
branch_labels = None
depends_on = None


NEW_IMAGES = {
    "iPhone 16 Pro": [
        "https://www.apple.com.cn/newsroom/images/2024/09/apple-debuts-iphone-16-pro-and-iphone-16-pro-max/article/Apple-iPhone-16-Pro-finish-lineup-240909_big.jpg.large_2x.jpg",
        "https://images.ctfassets.net/8u6rn6zuzcbm/1vBHAjYl0SSQ6GgOtzaPNX/8f530af951f8b3f85ab3834761ad3157/iPhone_16_Pro_Black_Titanium_PDP_Image_Position_5__WWEN.png?fit=fill&fm=webp&q=100&w=1100",
        "https://product.hstatic.net/200000348419/product/pro_hero_87e38c74b3df40a897a1fcda944d938a_master.png",
    ],
    "iPhone 16 Pro Max": [
        "https://www.apple.com.cn/newsroom/images/2024/09/apple-debuts-iphone-16-pro-and-iphone-16-pro-max/article/Apple-iPhone-16-Pro-finish-lineup-240909_big.jpg.large_2x.jpg",
        "https://images.ctfassets.net/8u6rn6zuzcbm/1vBHAjYl0SSQ6GgOtzaPNX/8f530af951f8b3f85ab3834761ad3157/iPhone_16_Pro_Black_Titanium_PDP_Image_Position_5__WWEN.png?fit=fill&fm=webp&q=100&w=1100",
        "https://product.hstatic.net/200000348419/product/pro_hero_87e38c74b3df40a897a1fcda944d938a_master.png",
    ],
    "iPhone 17 Pro": [
        "https://www.apple.com/v/iphone-17-pro/g/images/meta/iphone-17-pro_specs__dmh6t574x92e_og.png",
        "https://f00.esfr.pl/foto/7/171358848481/cb0e7e6d04cfb4cd24f3ddd6f185766c/apple-iphone-17-pro-256gb-pomaranczowy%2C171358848481_5.webp",
        "https://cassette.sphdigital.com.sg/image/hardwarezone/3844b5949c3050471c10ff07ffa52e5cc49b9037d04eea79f0b430171c6a40f5?q=85&w=1000",
        "https://img.gazeta.press/files3/814/21673814/upload-41-pic4_zoom-1500x1500-71139.jpg",
    ],
    "iPhone 17 Pro Max": [
        "https://www.apple.com/v/iphone-17-pro/g/images/meta/iphone-17-pro_specs__dmh6t574x92e_og.png",
        "https://f00.esfr.pl/foto/7/171358848481/cb0e7e6d04cfb4cd24f3ddd6f185766c/apple-iphone-17-pro-256gb-pomaranczowy%2C171358848481_5.webp",
        "https://cassette.sphdigital.com.sg/image/hardwarezone/3844b5949c3050471c10ff07ffa52e5cc49b9037d04eea79f0b430171c6a40f5?q=85&w=1000",
        "https://img.gazeta.press/files3/814/21673814/upload-41-pic4_zoom-1500x1500-71139.jpg",
    ],
}

OLD_IMAGES = {
    "iPhone 16 Pro": [
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/ca/e3/cae37597b291a66e5e5e9474305f3889/250331120242682014.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/b0/30/b030685c80010168ffc9493637ee2c5b/250331120242711624.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/47/03/4703b344b5757d3fccec3aaed827cfd0/250331120242729918.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/c0/2d/c02dde0e919325957a53333f690e2873/250331120242799924.webp",
    ],
    "iPhone 16 Pro Max": [
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/12/57/125786f364088a25b912d201a662eb4b/250331120300589869.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/93/06/93068573c5e93b1ed42f03d5c492b387/250331120300619347.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/07/38/0738ffb6fb601ed83f6afd28909abf74/250331120300638622.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/b9/f0/b9f06c7376cc478a009c44fbf708b39f/250331120300694804.webp",
    ],
    "iPhone 17 Pro": [
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/rt%3Afill/w%3A900/plain/s3%3A/cms/product/a9/6c/a96c19277c05e15cfeeacee84a370ba0/250915140025661602.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/rt%3Afill/w%3A900/plain/s3%3A/cms/product/ce/92/ce92f45759e9ae3f89b740ac76991641/250915140025681771.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/rt%3Afill/w%3A900/plain/s3%3A/cms/product/b4/d4/b4d41565c9b2759816dbcdd7cc78c6f9/250915140025697317.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/rt%3Afill/w%3A900/plain/s3%3A/cms/product/f4/3c/f43c0457fb6dc95d8cbde81219c0ae66/250915140025724229.webp",
    ],
    "iPhone 17 Pro Max": [
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/a3/44/a34423b7b08300fde0625964a0130f66/250915140035204152.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/fd/0c/fd0c3a2ac586503cfa3bdecf1f0a8b9c/250915140035223282.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/d7/36/d736e36c48727e1118cf0840429d4571/250915140035245690.webp",
        "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/bb/3a/bb3a998e402de8aa3b6246a47e950de5/250915140035270054.webp",
    ],
}


def _set_images(conn, images):
    products = sa.table(
        "products",
        sa.column("brand", sa.String),
        sa.column("model", sa.String),
        sa.column("image_url", sa.String),
        sa.column("gallery_images", sa.JSON),
    )
    for model, urls in images.items():
        conn.execute(
            products.update()
            .where(products.c.brand == "Apple", products.c.model == model)
            .values(image_url=urls[0], gallery_images=urls)
        )


def upgrade():
    _set_images(op.get_bind(), NEW_IMAGES)


def downgrade():
    _set_images(op.get_bind(), OLD_IMAGES)
