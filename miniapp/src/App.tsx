import { FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Search, SlidersHorizontal, Smartphone, CreditCard, Package, Home, ChevronRight, ChevronLeft,
  Globe2, X, ShieldCheck, Plus, RefreshCw, Check, Ban,
  Box, Image as ImageIcon, ExternalLink, Users, Activity, CalendarDays, BarChart3, Percent, Flame, Star
} from "lucide-react";

type Variant = { id: number; color: string; storage_gb: number; ram_gb: number; price_uzs: string };
type ProductFormVariant = { id?: number; color: string; storage_gb: string; ram_gb: string; price_uzs: string };
type ProductSpecs = { battery_health:string; appearance:string; body_condition:string; functionality:string; repair_history:string; accessories:string; chipset:string; cpu:string; gpu:string; display:string; display_tech:string; refresh_rate:string; rear_camera:string; front_camera:string; video:string; battery_mah:string; charging:string; wireless_charging:string; os:string; protection:string; weight_g:string; connectivity:string; sim:string; extras:string };
const emptySpecs: ProductSpecs = { battery_health:"", appearance:"", body_condition:"", functionality:"", repair_history:"", accessories:"", chipset:"", cpu:"", gpu:"", display:"", display_tech:"", refresh_rate:"", rear_camera:"", front_camera:"", video:"", battery_mah:"", charging:"", wireless_charging:"", os:"", protection:"", weight_g:"", connectivity:"", sim:"", extras:"" };
const compareSpecGroups: {title:string; rows:[string,keyof ProductSpecs][]}[] = [
 {title:"Производительность",rows:[["Процессор / чипсет","chipset"],["CPU","cpu"],["Графика (GPU)","gpu"],["Операционная система","os"]]},
 {title:"Экран",rows:[["Диагональ и разрешение","display"],["Тип матрицы","display_tech"],["Частота обновления","refresh_rate"]]},
 {title:"Камеры",rows:[["Основные камеры","rear_camera"],["Фронтальная камера","front_camera"],["Видеосъёмка","video"]]},
 {title:"Корпус и связь",rows:[["Защита от воды и пыли","protection"],["Вес","weight_g"],["Связь и интерфейсы","connectivity"],["SIM","sim"],["Дополнительно","extras"]]}
];
type Product = {
  id: number; brand: string; model: string; description: string; specifications?: Partial<ProductSpecs> | null; condition: string; seller_type?: "store" | "user"; discount_percent?: number; is_featured?: boolean;
  image_url: string | null; gallery_images?: string[]; is_active?: boolean; variants: Variant[];
};
type StoreOrder = {
  id: number; amount_uzs: string; status: string; payment_status: string;
  brand: string; model: string; image_url: string | null; color: string;
  storage_gb: number; ram_gb: number;
};
type AdminOrder = StoreOrder & { customer: string; phone: string; address: string; variant_id: number };
type Application = {
  id: number; customer: string; phone: string; address: string; variant_id: number;
  username: string | null; telegram_id: number | null; product: string; color: string;
  storage_gb: number; ram_gb: number; passport_front_uploaded?: boolean;
  term_months: number; down_payment_uzs: string | null; status: string; admin_note: string;
};
type BotSettings = { sell_phone_url: string; support_username: string; hero_title: string; hero_subtitle: string; announcement_text: string };
type BroadcastResult = { status?: string; processed?: number; total: number; sent: number; failed: number; blocked: number; details: { telegram_id: number; reason: string }[] };
type UserStatistics = { total_users: number; active_24h: number; active_7d: number; new_today: number; new_7d: number; new_30d: number; paid_orders: number; revenue_uzs: string; average_check_uzs: string; languages: { language: string; count: number }[]; daily_registrations: { date: string; count: number }[]; updated_at?: string; };
type TelegramWebApp = { initData: string; initDataUnsafe?: { user?: { id?: number; first_name?: string } }; ready?: () => void; expand?: () => void; openLink?: (url: string) => void };
declare global { interface Window { Telegram?: { WebApp?: TelegramWebApp } } }

const API = "https://avero-api-production-776f8545.up.railway.app";
const ADMIN_TELEGRAM_ID = 8439040735;
const money = (value: string | number, lang: "ru" | "uz" = "ru") => new Intl.NumberFormat(lang === "uz" ? "uz-UZ" : "ru-RU").format(Number(value || 0)) + (lang === "uz" ? " soʻm" : " сум");
const statusLabels: Record<string, string> = {
  awaiting_payment: "Ожидает оплаты", pending: "Ожидает оплаты", paid: "Оплачен",
  assembling: "Собирается", courier: "Передан курьеру", delivered: "Доставлен",
  cancelled: "Отменён", approved: "Одобрена", rejected: "Отклонена"
};
const statusText = (value: string, lang: "ru" | "uz" = "ru") => (lang === "uz" ? ({ awaiting_payment: "Toʻlov kutilmoqda", pending: "Koʻrib chiqilmoqda", paid: "Toʻlangan", assembling: "Tayyorlanmoqda", courier: "Kuryerga topshirildi", delivered: "Yetkazildi", cancelled: "Bekor qilindi", approved: "Tasdiqlandi", rejected: "Rad etildi" } as Record<string,string>)[value] : statusLabels[value]) || value;
const statusClass = (value: string) => ["paid", "delivered", "approved"].includes(value) ? "good" :
  ["cancelled", "rejected"].includes(value) ? "bad" : "waiting";

// FastAPI may return validation details as arrays/objects. Never pass those
// directly to Error(), which would display the unhelpful "[object Object]".
const readableApiError = (value: unknown, fallback: string): string => {
  if (typeof value === "string" && value.trim()) return value;
  if (Array.isArray(value)) {
    const messages = value.map((item: any) => {
      if (typeof item === "string") return item;
      if (item && typeof item === "object") {
        const message = item.msg ?? item.message ?? item.detail;
        const location = Array.isArray(item.loc) ? item.loc.filter((part: unknown) => part !== "body").join(".") : "";
        if (typeof message === "string") return location ? `${location}: ${message}` : message;
      }
      return "";
    }).filter(Boolean);
    if (messages.length) return messages.join("; ");
  }
  if (value && typeof value === "object") {
    const item = value as Record<string, unknown>;
    for (const key of ["message", "msg", "detail", "error"]) {
      if (typeof item[key] === "string" && (item[key] as string).trim()) return item[key] as string;
    }
    try { return JSON.stringify(value) || fallback; } catch { /* use fallback */ }
  }
  return fallback;
};

export default function App() {
  const webApp = window.Telegram?.WebApp;
  const initData = webApp?.initData || "";
  // Telegram may expose the signed user payload before initDataUnsafe is populated.
  // Parse the same user object from initData as a fallback; the API still verifies its signature.
  let telegramId = webApp?.initDataUnsafe?.user?.id;
  if (!telegramId && initData) {
    try {
      const rawUser = new URLSearchParams(initData).get("user");
      if (rawUser) telegramId = JSON.parse(rawUser)?.id;
    } catch { /* Invalid initData is rejected by the backend. */ }
  }
  const isAdmin = Number(telegramId) === ADMIN_TELEGRAM_ID;

  const [products, setProducts] = useState<Product[]>([]);
  const [productsLoading, setProductsLoading] = useState(true);
  const [apiError, setApiError] = useState("");
  const [query, setQuery] = useState("");
  const [sortBy, setSortBy] = useState("newest");
  const [conditionFilter, setConditionFilter] = useState("all");
  const [compareIds, setCompareIds] = useState<number[]>([]);
  const [showCompare, setShowCompare] = useState(false);
  const [adminOrderSearch, setAdminOrderSearch] = useState("");
  const [adminOrderFilter, setAdminOrderFilter] = useState("all");
  const [broadcastHistory, setBroadcastHistory] = useState<any[]>([]);
  const [tab, setTab] = useState<"home" | "install" | "orders" | "admin">("home");
  const [adminSection, setAdminSection] = useState<"overview" | "statistics" | "broadcast" | "products" | "discounts" | "orders" | "applications" | "settings">("overview");
  const [lang, setLang] = useState<"ru" | "uz">("ru");
  const [category, setCategory] = useState("Все");
  const [chosen, setChosen] = useState<Product | null>(null);
  const [chosenImageIndex, setChosenImageIndex] = useState(0);
  const [lightboxOpen, setLightboxOpen] = useState(false);
  const [photoZoom, setPhotoZoom] = useState({ scale: 1, x: 0, y: 0 });
  const photoTouchRef = useRef<{distance:number;scale:number;centerX:number;centerY:number;x:number;y:number;lastX:number;lastY:number}>({distance:0,scale:1,centerX:0,centerY:0,x:0,y:0,lastX:0,lastY:0});
  const [variantId, setVariantId] = useState(0);
  const [mode, setMode] = useState<"order" | "installment">("order");
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [address, setAddress] = useState("");
  const [passportFront, setPassportFront] = useState<File | null>(null);
  const [passportConsent, setPassportConsent] = useState(false);
  const [pendingApplicationId, setPendingApplicationId] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [orders, setOrders] = useState<StoreOrder[]>([]);
  const [ordersLoading, setOrdersLoading] = useState(false);
  const [adminOrders, setAdminOrders] = useState<AdminOrder[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [adminProducts, setAdminProducts] = useState<Product[]>([]);
  const [discountDrafts, setDiscountDrafts] = useState<Record<number, string>>({});
  const [discountSavingId, setDiscountSavingId] = useState<number | null>(null);
  const [featuredSavingId, setFeaturedSavingId] = useState<number | null>(null);
  const [adminLoading, setAdminLoading] = useState(false);
  const [userStatistics, setUserStatistics] = useState<UserStatistics | null>(null);
  const [statisticsLoading, setStatisticsLoading] = useState(false);
  const [broadcastText, setBroadcastText] = useState("");
  const [broadcastButtonText, setBroadcastButtonText] = useState("");
  const [broadcastButtonUrl, setBroadcastButtonUrl] = useState("");
  const [broadcastFile, setBroadcastFile] = useState<File | null>(null);
  const [broadcastSending, setBroadcastSending] = useState(false);
  const [broadcastResult, setBroadcastResult] = useState<BroadcastResult | null>(null);
  const [botSettings, setBotSettings] = useState<BotSettings>({ sell_phone_url: "", support_username: "", hero_title: "", hero_subtitle: "", announcement_text: "" });
  const [settingsSaving, setSettingsSaving] = useState(false);
  const [adminError, setAdminError] = useState("");
  const [downPayments, setDownPayments] = useState<Record<number, string>>({});
  const [editingProductId, setEditingProductId] = useState<number | null>(null);
  const [productPhotoFiles, setProductPhotoFiles] = useState<File[]>([]);
  const [productForm, setProductForm] = useState<{brand:string;model:string;description:string;specifications:ProductSpecs;condition:string;seller_type:"store"|"user";image_url:string;variants:ProductFormVariant[]}>({
    brand: "", model: "", description: "", specifications: {...emptySpecs}, condition: "new", seller_type: "store", image_url: "",
    variants: [{ color: "Black", storage_gb: "256", ram_gb: "8", price_uzs: "" }]
  });
  const [productSaving, setProductSaving] = useState(false);
  const [deletingProductId, setDeletingProductId] = useState<number | null>(null);
  const [adminNotice, setAdminNotice] = useState("");
  const [passportPreview, setPassportPreview] = useState<{ id: number; url: string; filename: string } | null>(null);

  const api = useCallback(async (path: string, options: RequestInit = {}) => {
    const headers = new Headers(options.headers || {});
    if (options.body && !(options.body instanceof FormData) && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
    if (initData) headers.set("X-Telegram-Init-Data", initData);
    const response = await fetch(API + path, { ...options, headers });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(readableApiError(data.detail ?? data.message ?? data, "Ошибка сервера"));
    return data;
  }, [initData]);

  const loadProducts = useCallback(async () => {
    setProductsLoading(true);
    setApiError("");
    try {
      const data = await api("/api/products");
      setProducts(Array.isArray(data) ? data : []);
    } catch (error) {
      setApiError(error instanceof Error ? error.message : "Не удалось загрузить каталог");
    } finally { setProductsLoading(false); }
  }, [api]);

  const loadOrders = useCallback(async () => {
    setOrdersLoading(true);
    try { setOrders(await api("/api/my/orders")); }
    catch (error) { setApiError(error instanceof Error ? error.message : "Не удалось загрузить заказы"); }
    finally { setOrdersLoading(false); }
  }, [api]);

  const loadAdmin = useCallback(async () => {
    setAdminLoading(true);
    setAdminError("");
    try {
      const [o, a, p, settings, settingsStats, history] = await Promise.all([
        api("/api/admin/orders"), api("/api/admin/installment-applications"), api("/api/admin/products"),
        api("/api/admin/bot-settings"), api("/api/admin/statistics"), api("/api/admin/broadcast-history")
      ]);
      setAdminOrders(o); setApplications(a); setAdminProducts(p); setUserStatistics(settingsStats); setBroadcastHistory(Array.isArray(history) ? history : []);
      setBotSettings({ sell_phone_url: settings?.sell_phone_url || "", support_username: settings?.support_username || "", hero_title: settings?.hero_title || "", hero_subtitle: settings?.hero_subtitle || "", announcement_text: settings?.announcement_text || "" });
    } catch (error) {
      setAdminError(error instanceof Error ? error.message : "Не удалось загрузить панель");
    } finally { setAdminLoading(false); }
  }, [api]);


  const sendBroadcast = async (event: FormEvent, testOnly = false) => {
    event.preventDefault();
    setAdminError(""); setAdminNotice(""); setBroadcastResult(null);
    if (!broadcastText.trim()) { setAdminError("Добавьте текст сообщения или подпись к медиа."); return; }
    if (Boolean(broadcastButtonText.trim()) !== Boolean(broadcastButtonUrl.trim())) {
      setAdminError("Заполните оба поля inline-кнопки или оставьте оба пустыми."); return;
    }
    if (!window.confirm(testOnly ? "Отправить тест только администратору?" : `Отправить рассылку всем пользователям AVERO (около ${userStatistics?.total_users ?? "—"})?`)) return;
    setBroadcastSending(true);
    try {
      const form = new FormData();
      form.append("text", broadcastText.trim());
      form.append("button_text", broadcastButtonText.trim());
      form.append("button_url", broadcastButtonUrl.trim());
      form.append("test_only", String(testOnly));
      if (broadcastFile) form.append("file", broadcastFile);
      const queued = await api("/api/admin/broadcast", { method: "POST", body: form }) as { job_id: string };
      let result: BroadcastResult & { status: string; processed: number; error?: string | null };
      for (let attempt = 0; attempt < 600; attempt++) {
        await new Promise(resolve => window.setTimeout(resolve, 1500));
        result = await api(`/api/admin/broadcast/${encodeURIComponent(queued.job_id)}`) as typeof result;
        setBroadcastResult(result);
        if (result.status === "completed") {
          setAdminNotice(testOnly ? "Тестовое сообщение отправлено администратору." : "Рассылка завершена. Ниже — отчёт по доставке.");
          try { setBroadcastHistory(await api("/api/admin/broadcast-history")); } catch { /* report remains visible */ }
          setBroadcastText(""); setBroadcastButtonText(""); setBroadcastButtonUrl(""); setBroadcastFile(null);
          const picker = document.getElementById("broadcast-file") as HTMLInputElement | null;
          if (picker) picker.value = "";
          return;
        }
        if (result.status === "failed") throw new Error(result.error || "Ошибка фоновой отправки");
      }
      throw new Error("Рассылка ещё выполняется. Откройте раздел позже, чтобы проверить результат.");
    } catch (error) {
      setAdminError(error instanceof Error ? error.message : "Не удалось выполнить рассылку");
    } finally { setBroadcastSending(false); }
  };

  const saveBotSettings = async (event: FormEvent) => {
    event.preventDefault(); setSettingsSaving(true); setAdminError(""); setAdminNotice("");
    try {
      const saved = await api("/api/admin/bot-settings", {
        method: "PATCH", body: JSON.stringify(botSettings)
      });
      setBotSettings(saved);
      setAdminNotice("Настройки кнопок бота сохранены. Новые значения появятся после следующего /start.");
    } catch (error) {
      setAdminError(error instanceof Error ? error.message : "Не удалось сохранить настройки кнопок");
    } finally { setSettingsSaving(false); }
  };

  useEffect(() => {
    webApp?.ready?.(); webApp?.expand?.();
    loadProducts();
    if (initData) api("/api/me").then((profile: { preferred_language?: "ru" | "uz" | null }) => { if (profile.preferred_language === "ru" || profile.preferred_language === "uz") setLang(profile.preferred_language); }).catch(() => undefined);
  }, [loadProducts, webApp, initData, api]);

  useEffect(() => {
    if (tab === "orders") loadOrders();
    if (tab === "admin" && isAdmin) loadAdmin();
  }, [tab, isAdmin, loadOrders, loadAdmin]);

  const filtered = useMemo(() => {
    const list = products.filter(p => (category === "Все" || p.brand === category) && (conditionFilter === "all" || p.condition === conditionFilter) && (`${p.brand} ${p.model}`).toLowerCase().includes(query.toLowerCase()));
    return [...list].sort((a,b) => { const rank=(p:Product)=>(p.discount_percent||0)>0?2:p.is_featured?1:0; if(rank(a)!==rank(b)) return rank(b)-rank(a); if (sortBy === "name") return (a.brand+a.model).localeCompare(b.brand+b.model); const price=(p:Product)=>Math.min(...p.variants.map(v=>Number(v.price_uzs)).filter(Number.isFinite)); if(sortBy==="price_asc") return price(a)-price(b); if(sortBy==="price_desc") return price(b)-price(a); return b.id-a.id; });
  }, [products, category, query, conditionFilter, sortBy]);
  const comparedProducts = products.filter(p => compareIds.includes(p.id));
  const toggleCompare = (id:number) => setCompareIds(current => current.includes(id) ? current.filter(x=>x!==id) : current.length<3 ? [...current,id] : current);

  const t = lang === "ru"
    ? { home: "Главная", install: "Рассрочка", orders: "Заказы", admin: "Админ", hero: "Технологии ближе", sub: "Выбирай свой следующий смартфон", catalog: "Популярные модели", all: "Все", search: "Поиск смартфона", buy: "Купить", apply: "В рассрочку", send: "Продолжить", name: "Ваше имя", phone: "Номер телефона", address: "Адрес доставки", order: "Покупка", plan: "Рассрочка 12 мес.", close: "Закрыть" }
    : { home: "Bosh sahifa", install: "Muddatli toʻlov", orders: "Buyurtmalar", admin: "Admin", hero: "Texnologiya yaqinroq", sub: "Keyingi smartfoningizni tanlang", catalog: "Ommabop modellar", all: "Barchasi", search: "Telefon qidirish", buy: "Xarid qilish", apply: "Muddatli toʻlov", send: "Davom etish", name: "Ismingiz", phone: "Telefon raqami", address: "Yetkazib berish manzili", order: "Xarid", plan: "12 oylik toʻlov", close: "Yopish" };

  const ui = lang === "uz" ? { installmentTitle:"12 oyga boʻlib toʻlash", installmentDesc:"Smartfonni tanlang va ariza yuboring. Administrator arizani koʻrib chiqib, boshlangʻich toʻlov shartlarini maʼlum qiladi.", ordersTitle:"Buyurtmalarim", ordersDesc:"Bu yerda toʻlov kutilayotgan va toʻlangan xaridlaringiz koʻrsatiladi.", emptyOrders:"Hozircha buyurtmalar yoʻq", emptyOrdersHint:"Katalogdan smartfon tanlang — rasmiylashtirilgan buyurtma shu yerda koʻrinadi.", goCatalog:"Katalogga oʻtish", loading:"Yuklanmoqda…", noProducts:"Hozircha katalogda mahsulotlar yoʻq.", noProductsInstall:"Hozircha mahsulotlar yoʻq.", more:"Batafsil", choose:"Tanlash", memory:"Xotira va konfiguratsiya", passport:"Pasport · old tomoni", consent:"Boʻlib toʻlash arizasini koʻrib chiqish uchun pasportning old tomonini qayta ishlashga roziman. Rasm shifrlanadi va faqat administratorga ochiq.", privacy:"Bu yerda bank rekvizitlari yoki karta maʼlumotlari soʻralmaydi. Toʻlov faqat himoyalangan toʻlov provayderi sahifasida amalga oshiriladi.", send:"Yuborish", sending:"Yuborilmoqda…", openTelegram:"Buyurtmani rasmiylashtirish uchun doʻkonni Telegram orqali oching.", uploadPassport:"Pasportning old tomonini yuklang va maʼlumotlarni qayta ishlashga rozilik bering.", applicationSent:"Ariza yuborildi, administrator Telegram orqali pasport rasmini oldi.", applicationSaved:"Ariza saqlandi, ammo Telegram administratorga xabar yuborilganini tasdiqlamadi. Administrator botda /start buyrugʻini bajarganini tekshiring.", orderCreated:"Buyurtma yaratildi. TolovGo sahifasida toʻlovni yakunlang. Buyurtma «Buyurtmalarim» boʻlimida koʻrinadi.", submitError:"Yuborib boʻlmadi", pay:"Toʻlash", paymentStatusPaid:"Toʻlangan", paymentStatusUnpaid:"Toʻlanmagan", orderPrefix:"BUYURTMA", orderStatus:"Buyurtma holati", awaiting:"Toʻlov kutilmoqda", assembling:"Tayyorlanmoqda", courier:"Kuryerga topshirildi", delivered:"Yetkazildi", cancelled:"Bekor qilindi", descriptionUsed:"Yaxshi ish holatidagi ishlatilgan smartfon. Sotuvdan oldin ekran, Face ID, kameralar, dinamiklar, tugmalar, batareya holati va taʼmirlash tarixi tekshiriladi.", descriptionNew:"Apple flagman smartfoni. Turli ichki xotira konfiguratsiyalari mavjud." } : { installmentTitle:"Рассрочка на 12 месяцев", installmentDesc:"Выбери смартфон и отправь заявку. Администратор рассмотрит её и сообщит условия первоначального взноса.", ordersTitle:"Мои заказы", ordersDesc:"Здесь отображаются оплаченные и ожидающие оплаты покупки.", emptyOrders:"Заказов пока нет", emptyOrdersHint:"Выбери смартфон в каталоге — он появится здесь после оформления.", goCatalog:"Перейти в каталог", loading:"Загружаем…", noProducts:"Пока нет товаров в каталоге.", noProductsInstall:"Товары пока не загружены.", more:"Подробнее", choose:"Выбрать", memory:"Память и конфигурация", passport:"Паспорт · лицевая сторона", consent:"Согласен на обработку лицевой стороны паспорта для рассмотрения заявки на рассрочку. Фото шифруется и доступно только администратору.", privacy:"Банковские реквизиты и данные карты здесь не запрашиваются. Оплата проводится только через защищённую страницу платёжного провайдера.", send:"Продолжить", sending:"Отправка…", openTelegram:"Откройте магазин через Telegram, чтобы оформить заказ.", uploadPassport:"Прикрепите лицевую сторону паспорта и подтвердите согласие на обработку данных.", applicationSent:"Заявка отправлена, администратор получил уведомление с фото паспорта в Telegram.", applicationSaved:"Заявка сохранена, но Telegram не подтвердил отправку уведомления администратору. Проверьте, что администратор запустил бота командой /start.", orderCreated:"Заказ создан. Завершите оплату на странице TolovGo. Заказ появится в разделе «Заказы».", submitError:"Не удалось отправить", pay:"Оплатить", paymentStatusPaid:"Оплачен", paymentStatusUnpaid:"Не оплачен", orderPrefix:"ЗАКАЗ", orderStatus:"Статус заказа", awaiting:"Ожидает оплаты", assembling:"Собирается", courier:"Передан курьеру", delivered:"Доставлен", cancelled:"Отменён", descriptionUsed:"Б/у смартфон в хорошем рабочем состоянии. Перед продажей проверяются экран, Face ID, камеры, динамики, кнопки, состояние аккумулятора и история ремонта.", descriptionNew:"Флагманский смартфон Apple. Доступны разные конфигурации встроенной памяти."};
  const tx = (ru: string, uz: string) => lang === "uz" ? uz : ru;
  const displayMoney = (value: string | number) => money(value, lang);
  const compareGroups = lang === "uz" ? [
    {title:"Ishlash unumdorligi",rows:[["Protsessor / chipset","chipset"],["CPU","cpu"],["Grafika (GPU)","gpu"],["Operatsion tizim","os"]] as [string,keyof ProductSpecs][]},
    {title:"Ekran",rows:[["Diagonal va aniqlik","display"],["Ekran turi","display_tech"],["Yangilanish chastotasi","refresh_rate"]] as [string,keyof ProductSpecs][]},
    {title:"Kameralar",rows:[["Asosiy kameralar","rear_camera"],["Old kamera","front_camera"],["Video yozish","video"]] as [string,keyof ProductSpecs][]},
    {title:"Korpus va aloqa",rows:[["Suv va changdan himoya","protection"],["Ogʻirligi","weight_g"],["Aloqa va interfeyslar","connectivity"],["SIM","sim"],["Qoʻshimcha","extras"]] as [string,keyof ProductSpecs][]}
  ] : compareSpecGroups;
  const localizedDescription = (description: string, condition: string, brand: string, model: string) => lang === "ru" ? description : condition === "used" ? ui.descriptionUsed : `${brand} ${model} smartfoni. Turli xotira konfiguratsiyalari mavjud.`;
  const open = (product: Product, selectedMode: "order" | "installment") => {
    setChosen(product); setChosenImageIndex(0); setLightboxOpen(false); setPhotoZoom({scale:1,x:0,y:0}); setVariantId(product.variants[0]?.id || 0); setMode(selectedMode); setNotice("");
    setPassportFront(null); setPassportConsent(false); setPendingApplicationId(null);
  };

  async function submitCheckout(event: FormEvent) {
    event.preventDefault();
    if (!chosen || !variantId) return;
    if (!initData) { setNotice(ui.openTelegram); return; }
    setBusy(true); setNotice("");
    try {
      if (mode === "installment") {
        if (!passportFront || !passportConsent) {
          setNotice(ui.uploadPassport);
          return;
        }
        let applicationId = pendingApplicationId;
        if (!applicationId) {
          const application = await api("/api/installment-applications", { method: "POST", body: JSON.stringify({ variant_id: variantId, name, phone, address }) });
          applicationId = application.id;
          setPendingApplicationId(applicationId);
        }
        const form = new FormData(); form.append("file", passportFront);
        const uploadResult = await api(`/api/installment-applications/${applicationId}/documents/front`, { method: "POST", body: form });
        setPendingApplicationId(null); setPassportFront(null); setPassportConsent(false);
        setNotice(uploadResult.admin_notification_sent
          ? ui.applicationSent
          : ui.applicationSaved);
      } else {
        const order = await api("/api/orders", { method: "POST", body: JSON.stringify({ variant_id: variantId, name, phone, address }) });
        const payment = await api(`/api/orders/${order.id}/tolovgo`, { method: "POST" });
        if (payment.pay_url) webApp?.openLink ? webApp.openLink(payment.pay_url) : window.location.assign(payment.pay_url);
        setNotice(ui.orderCreated);
      }
    } catch (error) { setNotice(error instanceof Error ? error.message : ui.submitError); }
    finally { setBusy(false); }
  }

  async function payOrder(orderId: number) {
    try {
      const payment = await api(`/api/orders/${orderId}/tolovgo`, { method: "POST" });
      if (payment.pay_url) webApp?.openLink ? webApp.openLink(payment.pay_url) : window.location.assign(payment.pay_url);
    } catch (error) { setApiError(error instanceof Error ? error.message : "Не удалось открыть оплату"); }
  }

  async function changeOrderStatus(orderId: number, status: string) {
    try {
      await api(`/api/admin/orders/${orderId}/status`, { method: "PATCH", body: JSON.stringify({ status }) });
      setAdminNotice(`Заказ #${orderId}: статус обновлён`); await loadAdmin();
    } catch (error) { setAdminError(error instanceof Error ? error.message : "Не удалось обновить заказ"); }
  }

  async function downloadPassport(id: number, side: "front" | "back") {
    try {
      const headers = new Headers();
      if (initData) headers.set("X-Telegram-Init-Data", initData);
      const response = await fetch(`${API}/api/admin/installment-applications/${id}/documents/${side}`, { headers });
      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(readableApiError(error.detail ?? error, "Не удалось открыть паспорт"));
      }
      const blob = await response.blob();
      if (!blob.size) throw new Error("Файл паспорта пустой");
      const type = response.headers.get("Content-Type") || blob.type;
      const extension = type.includes("png") ? "png" : type.includes("webp") ? "webp" : "jpg";
      const url = URL.createObjectURL(blob);
      setPassportPreview({ id, url, filename: `AVERO-passport-${id}-front.${extension}` });
      setAdminError("");
    } catch (error) { setAdminError(error instanceof Error ? error.message : "Не удалось открыть паспорт"); }
  }

  function closePassportPreview() {
    if (passportPreview?.url) URL.revokeObjectURL(passportPreview.url);
    setPassportPreview(null);
  }

  useEffect(() => () => {
    if (passportPreview?.url) URL.revokeObjectURL(passportPreview.url);
  }, [passportPreview]);

  async function decideApplication(id: number, status: "approved" | "rejected") {
    const amount = Number(downPayments[id] || 0);
    if (status === "approved" && amount <= 0) { setAdminError("Укажи первоначальный взнос для одобрения."); return; }
    try {
      const result = await api(`/api/admin/installment-applications/${id}/decision`, {
        method: "POST", body: JSON.stringify({ status, down_payment_uzs: status === "approved" ? amount : null, admin_note: "" })
      });
      setAdminNotice(result.notification_sent ? `Заявка #${id}: решение сохранено, уведомление отправлено клиенту.` : `Заявка #${id}: решение сохранено, но Telegram не доставил уведомление. Проверьте, что клиент запускал бота.`); await loadAdmin();
    } catch (error) { setAdminError(error instanceof Error ? error.message : "Не удалось сохранить решение"); }
  }

  function updateVariant(index: number, field: "color" | "storage_gb" | "ram_gb" | "price_uzs", value: string) {
    setProductForm(current => ({
      ...current,
      variants: current.variants.map((variant, i) => i === index ? { ...variant, [field]: value } : variant)
    }));
  }

  function editProduct(product: Product) {
    setEditingProductId(product.id);
    setProductForm({
      brand: product.brand, model: product.model, description: product.description || "",
      condition: product.condition || "new", seller_type: product.seller_type || "store", image_url: product.image_url || "",
      specifications: {...emptySpecs, ...(product.specifications || {})},
      variants: (() => {
        const existing = product.variants.map(v => ({ id: v.id, color: v.color, storage_gb: String(v.storage_gb),
          ram_gb: String(v.ram_gb), price_uzs: String(v.price_uzs) }));
        const isIPhone17ProMax = product.brand.toLowerCase() === "apple" &&
          product.model.toLowerCase().replace(/\s+/g, " ").includes("iphone 17 pro max");
        if (isIPhone17ProMax && existing.length === 1 && existing[0].color.toLowerCase() === "black") {
          const base = existing[0];
          return [base, ...["Deep Blue", "Silver", "Cosmic Orange"].map(color => ({
            color, storage_gb: base.storage_gb, ram_gb: base.ram_gb, price_uzs: base.price_uzs
          }))];
        }
        return existing;
      })()
    });
    setProductPhotoFiles([]);
    setAdminNotice("Редактирование товара " + product.brand + " " + product.model);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function resetProductForm() {
    setEditingProductId(null); setProductPhotoFiles([]);
    setProductForm({ brand: "", model: "", description: "", specifications: {...emptySpecs}, condition: "new", seller_type: "store", image_url: "",
      variants: [{ color: "Black", storage_gb: "256", ram_gb: "8", price_uzs: "" }] });
  }

  async function uploadProductPhoto(productId: number, file: File) {
    const form = new FormData(); form.append("file", file);
    await api(`/api/admin/products/${productId}/photos?slot=gallery`, { method: "POST", body: form });
  }

  async function saveProduct(event: FormEvent) {
    event.preventDefault(); setProductSaving(true); setAdminError(""); setAdminNotice("");
    try {
      const payload = {
        brand: productForm.brand, model: productForm.model, description: productForm.description,
        specifications: Object.fromEntries(Object.entries(productForm.specifications).filter(([,value]) => value.trim())),
        condition: productForm.condition, seller_type: productForm.seller_type, image_url: productForm.image_url || null,
        variants: productForm.variants.map(variant => ({
          ...(variant.id ? { id: variant.id } : {}),
          color: variant.color, storage_gb: Number(variant.storage_gb),
          ram_gb: Number(variant.ram_gb), price_uzs: Number(variant.price_uzs)
        }))
      };
      const saved = await api(editingProductId ? `/api/admin/products/${editingProductId}` : "/api/admin/products", {
        method: editingProductId ? "PATCH" : "POST", body: JSON.stringify(payload)
      });
      const productId = editingProductId || saved.id;
      for (const photo of productPhotoFiles) await uploadProductPhoto(productId, photo);
      resetProductForm();
      setAdminNotice(editingProductId ? "Изменения и фотографии товара сохранены." : "Товар добавлен в каталог.");
      await loadAdmin(); await loadProducts();
    } catch (error) { setAdminError(error instanceof Error ? error.message : "Не удалось сохранить товар"); }
    finally { setProductSaving(false); }
  }

  async function saveProductDiscount(product: Product) {
    const raw = discountDrafts[product.id] ?? String(product.discount_percent || 0);
    const percent = Number(raw);
    if (!Number.isInteger(percent) || percent < 0 || percent > 90) { setAdminError("Скидка должна быть целым числом от 0 до 90%."); return; }
    setDiscountSavingId(product.id); setAdminError(""); setAdminNotice("");
    try {
      await api(`/api/admin/products/${product.id}/discount`, { method: "PATCH", body: JSON.stringify({ discount_percent: percent }) });
      setAdminProducts(current => current.map(item => item.id === product.id ? { ...item, discount_percent: percent } : item));
      setProducts(current => current.map(item => item.id === product.id ? { ...item, discount_percent: percent } : item));
      setAdminNotice(percent ? `Скидка ${percent}% применена к ${product.brand} ${product.model}.` : `Скидка для ${product.brand} ${product.model} отключена.`);
    } catch (error) { setAdminError(error instanceof Error ? error.message : "Не удалось сохранить скидку"); }
    finally { setDiscountSavingId(null); }
  }

  async function toggleFeatured(product: Product) {
    setFeaturedSavingId(product.id); setAdminError("");
    try { const is_featured = !product.is_featured; await api(`/api/admin/products/${product.id}/featured`, {method:"PATCH",body:JSON.stringify({is_featured})}); setAdminProducts(current=>current.map(p=>p.id===product.id?{...p,is_featured}:p)); setProducts(current=>current.map(p=>p.id===product.id?{...p,is_featured}:p)); setAdminNotice(is_featured?"Товар закреплён в топе каталога.":"Закрепление снято."); }
    catch(error){setAdminError(error instanceof Error?error.message:"Не удалось изменить топ");} finally{setFeaturedSavingId(null);}
  }

  async function toggleProduct(product: Product) {
    try {
      await api(`/api/admin/products/${product.id}/active`, { method: "PATCH", body: JSON.stringify({ is_active: !product.is_active }) });
      await loadAdmin(); await loadProducts();
    } catch (error) { setAdminError(error instanceof Error ? error.message : "Не удалось изменить товар"); }
  }

  async function deleteProduct(product: Product) {
    const title = `${product.brand} ${product.model}`;
    if (!window.confirm(`Удалить товар «${title}» без возможности восстановления? Если он связан с заказами или заявками, сервер заблокирует удаление.`)) return;
    setDeletingProductId(product.id); setAdminError(""); setAdminNotice("");
    try {
      await api(`/api/admin/products/${product.id}`, { method: "DELETE" });
      if (editingProductId === product.id) resetProductForm();
      setAdminNotice(`Товар «${title}» удалён.`);
      await loadAdmin(); await loadProducts();
    } catch (error) { setAdminError(error instanceof Error ? error.message : "Не удалось удалить товар"); }
    finally { setDeletingProductId(null); }
  }

  const optimizedImage = (url: string, width: number) => `https://images.weserv.nl/?url=${encodeURIComponent(url)}&w=${width}&h=${width}&fit=contain&output=webp&q=78`;
  const productColors = (product: Product) => Array.from(new Set(product.variants.map(v => v.color)));
  const discountedPrice = (price: string | number, product: Product) => Math.round(Number(price || 0) * (100 - (product.discount_percent || 0)) / 100);
  const chosenImages = chosen ? (chosen.gallery_images?.length ? chosen.gallery_images : chosen.image_url ? [chosen.image_url] : []) : [];
  const chosenColors = chosen ? productColors(chosen) : [];
  const currentColor = chosen?.variants.find(v => v.id === variantId)?.color || chosenColors[0] || "Основной";
  const variantsForColor = chosen?.variants.filter(v => v.color === currentColor) || [];
  const colorHex = (color: string) => {
    const c = color.toLowerCase();
    if (c.includes("midnight green")) return "#728c78";
    if (c.includes("black") || c === "midnight" || c.includes("charcoal")) return "#20242b";
    if (c.includes("white") || c.includes("silver") || c.includes("glacier") || c.includes("starlight")) return "#e7eaf0";
    if (c.includes("pink") || c.includes("blush") || c.includes("rose")) return "#e9aebe";
    if (c.includes("purple") || c.includes("violet") || c.includes("lilac") || c.includes("lavender")) return "#9b83d7";
    if (c.includes("blue") || c.includes("navy") || c.includes("icy")) return "#547da9";
    if (c.includes("green") || c.includes("graygreen")) return "#728c78";
    if (c.includes("gold") || c.includes("champagne")) return "#c8a76d";
    if (c.includes("orange") || c.includes("copper")) return "#d77a3f";
    if (c.includes("red") || c.includes("burgundy") || c.includes("brown")) return "#8d3945";
    if (c.includes("gray") || c.includes("grey") || c.includes("titanium")) return "#8a8d96";
    if (c.includes("yellow")) return "#e5c34d";
    return "#8d95a8";
  };
  const selectColor = (color: string) => {
    const matching = chosen?.variants.find(v => v.color === color);
    if (matching) setVariantId(matching.id);
  };

  const productCard = (product: Product, installment = false) => {
    const prices = product.variants.map(variant => Number(variant.price_uzs)).filter(Number.isFinite);
    const startingPrice = prices.length ? Math.min(...prices) : 0;
    const salePrice = discountedPrice(startingPrice, product);
    const discount = product.discount_percent || 0;
    return (
      <article className="product" key={product.id}>
        <div className="phone-art">{discount > 0 && <span className="sale-ribbon"><Flame size={12} fill="currentColor"/> АКЦИЯ · −{discount}%</span>}<div className="phone-gallery">{(product.gallery_images?.length ? product.gallery_images : product.image_url ? [product.image_url] : []).slice(0, 5).map((url, i) => <div className="gallery-slide" key={`${url}-${i}`}><img className="gallery-main" src={optimizedImage(url, 420)} alt={`${product.model} · фото ${i+1}`} loading="lazy" decoding="async" /></div>)}{!product.image_url && !product.gallery_images?.length && <Smartphone size={62} />}</div></div>
        <div className="card-color-list" aria-label={tx("Доступные цвета","Mavjud ranglar")}>{productColors(product).map(color => <span key={color} title={color} className="card-color-dot" style={{ backgroundColor: colorHex(color) }} />)}</div>
        <div className="product-info product-info-compact">
          <h3>{product.brand} {product.model}</h3>
          <span className={`seller-source-badge ${product.seller_type === "user" ? "from-user" : "from-store"}`}>{product.seller_type === "user" ? tx("От пользователя","Foydalanuvchidan") : tx("Магазин AVERO","AVERO doʻkoni")}</span>
          <div className="product-price">{discount > 0 && <del>{prices.length > 1 ? (lang === "uz" ? `${displayMoney(startingPrice)} dan` : `от ${displayMoney(startingPrice)}`) : displayMoney(startingPrice)}</del>}<strong>{prices.length > 1 ? (lang === "uz" ? `${displayMoney(salePrice)} dan` : `от ${displayMoney(salePrice)}`) : displayMoney(salePrice)}</strong>{discount > 0 && <span className="discount-chip">−{discount}%</span>}</div>
          <button className="choose" onClick={() => open(product, installment ? "installment" : "order")}>{installment ? ui.choose : ui.more}<ChevronRight size={16} /></button>
          {!installment && <button type="button" className="compare-toggle" onClick={() => toggleCompare(product.id)}>{compareIds.includes(product.id) ? tx("✓ В сравнении","✓ Taqqoslashda") : tx("＋ Сравнить","＋ Taqqoslash")}</button>}
        </div>
      </article>
    );
  };

  const orderCard = (order: StoreOrder, admin = false) => (
    <article className="order-card" key={order.id}>
      <div className="order-photo">{order.image_url ? <img src={order.image_url} alt={order.model} loading="lazy" decoding="async" /> : <Smartphone size={42} />}</div>
      <div className="order-main">
        <div className="order-top"><span>{ui.orderPrefix} #{order.id}</span><span className={`status ${statusClass(order.payment_status)}`}>{order.payment_status === "paid" ? ui.paymentStatusPaid : ui.paymentStatusUnpaid}</span></div>
        <h3>{order.brand} {order.model}</h3>
        <p>{order.color} · {order.storage_gb} GB · RAM {order.ram_gb} GB</p>
        <strong>{displayMoney(order.amount_uzs)}</strong>
        <div className="order-bottom"><span className={`status ${statusClass(order.status)}`}>{statusText(order.status, lang)}</span>{!admin && order.payment_status !== "paid" && <button className="pay-button" onClick={() => payOrder(order.id)}>{ui.pay} <ExternalLink size={13} /></button>}</div>
        {!admin && <div className="order-timeline">{(lang === "uz" ? ["Toʻlov","Tayyorlash","Kuryer","Yetkazildi"] : ["Оплата","Сборка","Курьер","Доставлен"]).map((label,index)=>{const stage=({awaiting_payment:0,pending:0,paid:1,assembling:1,courier:2,delivered:3,cancelled:-1} as Record<string,number>)[order.status] ?? 0;return <span key={label} className={index<=stage?"done":""}>{label}</span>;})}</div>}
        {admin && <div className="admin-order-control"><label>{ui.orderStatus}</label><select value={order.status} onChange={e => changeOrderStatus(order.id, e.target.value)}><option value="awaiting_payment">{ui.awaiting}</option><option value="assembling">{ui.assembling}</option><option value="courier">{ui.courier}</option><option value="delivered">{ui.delivered}</option><option value="cancelled">{ui.cancelled}</option></select></div>}
      </div>
    </article>
  );

  return <div className="shell">
    <header>
      <div className="brand"><span className="logo">A</span><b>AVERO</b><button className="lang" onClick={() => { const next = lang === "ru" ? "uz" : "ru"; setLang(next); if (initData) api("/api/me/language", { method: "PATCH", body: JSON.stringify({ preferred_language: next }) }).catch(() => undefined); }}><Globe2 size={15} />{lang.toUpperCase()}</button></div>
      {tab === "home" && <div className="search"><Search size={18} /><input value={query} onChange={e => setQuery(e.target.value)} placeholder={t.search} /><SlidersHorizontal size={18} /></div>}
    </header>

    {tab === "home" && <>
      <section className="hero"><div className="eyebrow">AVERO PREMIUM STORE</div><h1>{lang === "uz" && botSettings.hero_title === "Технологии ближе" ? t.hero : botSettings.hero_title || t.hero}<br /><span>{tx("в твоём стиле.","oʻz uslubingda.")}</span></h1><p>{lang === "uz" && botSettings.hero_subtitle === "Выбирай свой следующий смартфон" ? t.sub : botSettings.hero_subtitle || t.sub}</p><div className="orb orb1" /><div className="orb orb2" /><div className="hero-foot">{tx("НОВАЯ КОЛЛЕКЦИЯ","YANGI TOʻPLAM")} <ChevronRight size={15} /></div></section>
      <div className="categories">{[t.all, ...Array.from(new Set(products.map(p => p.brand)))].map(item => <button key={item} className={category === (item === t.all ? "Все" : item) ? "active" : ""} onClick={() => setCategory(item === t.all ? "Все" : item)}>{item}</button>)}</div>
      {botSettings.announcement_text && <div className="store-announcement">{botSettings.announcement_text}</div>}
      <div className="catalog-tools"><label>{tx("Состояние","Holati")} <select value={conditionFilter} onChange={e=>setConditionFilter(e.target.value)}><option value="all">{tx("Любое","Barchasi")}</option><option value="new">{tx("Новый","Yangi")}</option><option value="used">{tx("Б/у","Ishlatilgan")}</option></select></label><label>{tx("Сортировка","Saralash")} <select value={sortBy} onChange={e=>setSortBy(e.target.value)}><option value="newest">{tx("Сначала новые","Avval yangilari")}</option><option value="price_asc">{tx("Сначала дешевле","Avval arzonlari")}</option><option value="price_desc">{tx("Сначала дороже","Avval qimmatlari")}</option><option value="name">{tx("По названию","Nomi boʻyicha")}</option></select></label></div>
      <div className="section-title"><div><small>{tx("ПОДОБРАНО ДЛЯ ВАС","SIZ UCHUN TANLANDI")}</small><h2>{t.catalog}</h2></div><span>{filtered.length} {tx("моделей","ta model")}</span></div>
      {compareIds.length > 0 && <div className="compare-tray"><span>{tx("Выбрано для сравнения:","Taqqoslash uchun tanlandi:")} {compareIds.length}/3</span><button onClick={() => setShowCompare(true)}>{tx("Сравнить","Taqqoslash")}</button><button onClick={() => setCompareIds([])}>{tx("Очистить","Tozalash")}</button></div>}
      {productsLoading ? <div className="empty-state"><RefreshCw className="spin" />{ui.loading}</div> : apiError ? <div className="empty-state error">{apiError}<button className="retry" onClick={loadProducts}>{tx("Повторить","Qayta urinish")}</button></div> : filtered.length ? <div className="products">{filtered.map(p => productCard(p))}</div> : <div className="empty-state">{ui.noProducts}</div>}
    </>}

    {tab === "install" && <section className="page-section">
      <div className="page-heading"><small>AVERO FLEX</small><h1>{ui.installmentTitle}</h1><p>{ui.installmentDesc}</p></div>
      {products.filter(p => (p.seller_type || "store") === "store").length ? <div className="products">{products.filter(p => (p.seller_type || "store") === "store").map(p => productCard(p, true))}</div> : <div className="empty-state">{tx("Товары магазина для рассрочки пока не добавлены.","Muddatli toʻlov uchun doʻkon mahsulotlari hali qoʻshilmagan.")}</div>}
    </section>}

    {tab === "orders" && <section className="page-section">
      <div className="page-heading"><small>{tx("ЛИЧНЫЙ КАБИНЕТ","SHAXSIY KABINET")}</small><h1>{ui.ordersTitle}</h1><p>{ui.ordersDesc}</p></div><a className="support-link" href={`https://t.me/${botSettings.support_username || "avero_support"}`} target="_blank" rel="noreferrer">{tx("Написать в поддержку","Qoʻllab-quvvatlash xizmatiga yozish")}</a>
      {apiError && <div className="inline-error">{apiError}</div>}
      {ordersLoading ? <div className="empty-state"><RefreshCw className="spin" />{tx("Загружаем заказы…","Buyurtmalar yuklanmoqda…")}</div> :
        orders.length ? <div className="order-list">{orders.map(o => orderCard(o))}</div> :
        <div className="empty-state"><Package size={34} /><b>{ui.emptyOrders}</b><span>{ui.emptyOrdersHint}</span><button className="retry" onClick={() => setTab("home")}>{ui.goCatalog}</button></div>}
    </section>}

    {tab === "admin" && isAdmin && <section className="page-section admin-page">
      <div className="page-heading admin-heading"><small>AVERO CONTROL CENTER</small><h1><ShieldCheck size={25} /> Админ-панель</h1><p>Управление магазином в одном месте.</p></div>
      <div className="admin-tabs">
        {([["overview","Обзор"],["statistics","Статистика"],["broadcast","Рассылка"],["products","Товары"],["discounts","Скидки"],["orders","Заказы"],["applications","Рассрочка"],["settings","Кнопки бота"]] as const).map(([key,label]) =>
          <button key={key} className={adminSection === key ? "active" : ""} onClick={() => setAdminSection(key)}>{label}</button>)}
      </div>
      {adminError && <div className="inline-error">{adminError}</div>}
      {adminNotice && <div className="inline-success">{adminNotice}</div>}
      {adminLoading && <div className="empty-state"><RefreshCw className="spin" />Обновляем данные…</div>}
      {!adminLoading && adminSection === "overview" && <>
        <div className="admin-stats">
          <div><span>Заказы</span><strong>{adminOrders.length}</strong></div>
          <div><span>Не оплачены</span><strong>{adminOrders.filter(o => o.payment_status !== "paid").length}</strong></div>
          <div><span>Заявки</span><strong>{applications.filter(a => a.status === "pending").length}</strong></div>
          <div><span>Товары</span><strong>{adminProducts.filter(p => p.is_active).length}</strong></div>
          <div><span>Выручка</span><strong>{displayMoney(userStatistics?.revenue_uzs || 0)}</strong></div>
          <div><span>Средний чек</span><strong>{displayMoney(userStatistics?.average_check_uzs || 0)}</strong></div>
        </div>
        <div className="admin-shortcuts"><button onClick={() => setAdminSection("orders")}><Package />Управление заказами<ChevronRight /></button><button onClick={() => setAdminSection("applications")}><CreditCard />Заявки на рассрочку<ChevronRight /></button><button onClick={() => setAdminSection("products")}><Box />Каталог товаров<ChevronRight /></button></div>
        <button className="refresh-button" onClick={loadAdmin}><RefreshCw size={15} />Обновить данные</button>
      </>}
      {!adminLoading && adminSection === "statistics" && <>
        <div className="statistics-header">
          <div><span className="statistics-kicker">АУДИТОРИЯ AVERO</span><h2>Статистика пользователей</h2><p>Регистрации и активность пользователей Mini App и Telegram.</p></div>
          <button className="refresh-button" disabled={statisticsLoading} onClick={async () => {
            setStatisticsLoading(true); setAdminError("");
            try { setUserStatistics(await api("/api/admin/statistics")); }
            catch (error) { setAdminError(error instanceof Error ? error.message : "Не удалось загрузить статистику"); }
            finally { setStatisticsLoading(false); }
          }}><RefreshCw size={14} className={statisticsLoading ? "spin" : ""}/>Обновить</button>
        </div>
        {userStatistics ? <>
          <div className="statistics-grid">
            <article className="statistics-card statistics-primary"><div><Users/><span>Всего пользователей</span></div><strong>{userStatistics.total_users.toLocaleString("ru-RU")}</strong><small>За всё время</small></article>
            <article className="statistics-card"><div><Activity/><span>Активны за 24 часа</span></div><strong>{userStatistics.active_24h.toLocaleString("ru-RU")}</strong><small>Возвращались в приложение</small></article>
            <article className="statistics-card"><div><Activity/><span>Активны за 7 дней</span></div><strong>{userStatistics.active_7d.toLocaleString("ru-RU")}</strong><small>Недельная аудитория</small></article>
            <article className="statistics-card"><div><CalendarDays/><span>Новые сегодня</span></div><strong>{userStatistics.new_today.toLocaleString("ru-RU")}</strong><small>Новые регистрации</small></article>
            <article className="statistics-card"><div><Users/><span>Новые за 7 дней</span></div><strong>{userStatistics.new_7d.toLocaleString("ru-RU")}</strong><small>Регистрации за неделю</small></article>
            <article className="statistics-card"><div><Users/><span>Новые за 30 дней</span></div><strong>{userStatistics.new_30d.toLocaleString("ru-RU")}</strong><small>Регистрации за месяц</small></article>
          </div>
          <section className="statistics-panel">
            <div className="statistics-panel-title"><h3><BarChart3 size={17}/> Регистрации за 7 дней</h3><span>По дням</span></div>
            <div className="registration-chart">
              {userStatistics.daily_registrations.map(day => {
                const max = Math.max(1, ...userStatistics.daily_registrations.map(item => item.count));
                const height = Math.max(5, day.count / max * 100);
                return <div className="registration-column" key={day.date} title={day.date + ": " + day.count}>
                  <strong>{day.count}</strong><div className="registration-track"><i style={{height: height + "%"}}/></div>
                  <small>{new Date(day.date + "T12:00:00").toLocaleDateString("ru-RU",{weekday:"short"})}</small>
                </div>;
              })}
            </div>
          </section>
          <section className="statistics-panel">
            <div className="statistics-panel-title"><h3><Globe2 size={17}/> Языки пользователей</h3><span>{userStatistics.languages.reduce((sum,item)=>sum+item.count,0)} пользователей</span></div>
            {userStatistics.languages.length ? <div className="language-list">{userStatistics.languages.map(item => <div className="language-row" key={item.language}><span>{item.language}</span><div><i style={{width:(userStatistics.total_users ? item.count/userStatistics.total_users*100 : 0) + "%"}}/></div><strong>{item.count}</strong></div>)}</div> : <div className="statistics-empty">Пока нет данных о языках.</div>}
          </section>
          <p className="statistics-updated">Данные обновлены: {userStatistics.updated_at ? new Date(userStatistics.updated_at).toLocaleString("ru-RU") : "сейчас"}</p>
        </> : <div className="empty-state"><BarChart3 size={30}/><b>Статистика пока недоступна</b><span>Нажмите «Обновить», чтобы повторить загрузку.</span><button className="retry" onClick={async()=>{setStatisticsLoading(true);try{setUserStatistics(await api("/api/admin/statistics"));}catch(e){setAdminError(e instanceof Error?e.message:"Ошибка загрузки");}finally{setStatisticsLoading(false);}}}>Загрузить статистику</button></div>}
      </>}

      {!adminLoading && adminSection === "broadcast" && <>
        <div className="statistics-header">
          <div><span className="statistics-kicker">AVERO · COMMUNICATIONS</span><h2>Рассылка пользователям</h2><p>Одно сообщение для всей аудитории, зарегистрированной в Telegram-боте.</p></div>
        </div>
        <form className="admin-form broadcast-form" onSubmit={sendBroadcast}>
          <div className="broadcast-audience"><Users size={19}/><div><strong>{userStatistics?.total_users?.toLocaleString("ru-RU") ?? "—"} получателей</strong><small>Вся известная аудитория AVERO</small></div></div>
          <label className="bot-setting-label">Текст сообщения</label>
          <textarea required rows={5} maxLength={1024} value={broadcastText} onChange={e => setBroadcastText(e.target.value)} placeholder="Напишите новость, акцию или объявление…"/>
          <div className="broadcast-counter">{broadcastText.length}/1024 символов · поддерживается обычный текст</div>
          <label className="bot-setting-label">Фото, GIF или видео · необязательно</label>
          <label className="broadcast-file">
            <ImageIcon size={19}/><span>{broadcastFile ? broadcastFile.name : "Выбрать медиафайл"}</span><input id="broadcast-file" type="file" accept="image/jpeg,image/png,image/webp,image/gif,video/mp4,video/quicktime" onChange={e => setBroadcastFile(e.target.files?.[0] || null)}/>
          </label>
          {broadcastFile && <button type="button" className="icon-button broadcast-remove" onClick={() => {setBroadcastFile(null);const picker=document.getElementById("broadcast-file") as HTMLInputElement|null;if(picker)picker.value="";}}>Убрать файл</button>}
          <div className="broadcast-divider"/>
          <div className="admin-block-title"><h3>Inline-кнопка под сообщением</h3><span className="admin-hint">Необязательно</span></div>
          <label className="bot-setting-label">Текст кнопки</label>
          <input maxLength={64} value={broadcastButtonText} onChange={e => setBroadcastButtonText(e.target.value)} placeholder="Например: Открыть каталог"/>
          <label className="bot-setting-label">Ссылка кнопки (HTTPS)</label>
          <input type="url" value={broadcastButtonUrl} onChange={e => setBroadcastButtonUrl(e.target.value)} placeholder="https://avero-miniapp-production.up.railway.app/"/>
          <p className="admin-hint">Кнопка появится под сообщением. Если поля пустые — сообщение отправится без кнопки.</p>
          <div className="broadcast-warning">Рассылка отправляется от имени Telegram-бота. Пользователи, заблокировавшие бота, не получат сообщение; Telegram отклонит такую отправку, а остальные сообщения продолжат отправляться.</div>
          <button type="button" className="retry" disabled={broadcastSending || !broadcastText.trim()} onClick={e => sendBroadcast(e as unknown as FormEvent, true)}>Отправить тест себе</button><button type="button" className="retry" disabled={broadcastSending || !broadcastText.trim()} onClick={e => sendBroadcast(e as unknown as FormEvent, true)}>Отправить тест себе</button><div className="broadcast-preview"><b>Предпросмотр сообщения</b><p>{broadcastText || "Текст появится здесь…"}</p>{broadcastFile && <small>Медиафайл: {broadcastFile.name}</small>}{broadcastButtonText && <span>{broadcastButtonText}</span>}</div><button className="choose broadcast-submit" disabled={broadcastSending || !broadcastText.trim()}>{broadcastSending ? "Отправляем аудитории…" : "Отправить всей аудитории"}</button>
        </form>
        <section className="statistics-panel"><div className="statistics-panel-title"><h3>История рассылок</h3><span>Последние 30</span></div>{broadcastHistory.length ? <div className="broadcast-history">{broadcastHistory.map(item=><article key={item.job_id}><b>{item.test_only?"Тест":"Рассылка"} · {item.media_type}</b><small>{new Date(item.created_at).toLocaleString("ru-RU")}</small><p>{item.message}</p><strong>{item.sent}/{item.total} доставлено · ошибок: {item.failed}</strong></article>)}</div> : <p className="statistics-empty">История появится после первой рассылки.</p>}</section>
        {broadcastResult && <section className="statistics-panel broadcast-report">
          <div className="statistics-panel-title"><h3>Отчёт о доставке</h3><span>Завершено</span></div>
          <div className="broadcast-report-grid"><div><small>Всего</small><strong>{broadcastResult.total}</strong></div><div><small>Доставлено</small><strong>{broadcastResult.sent}</strong></div><div><small>Ошибки</small><strong>{broadcastResult.failed}</strong></div><div><small>Заблокировали бота</small><strong>{broadcastResult.blocked}</strong></div></div>
          {broadcastResult.details.length > 0 && <div className="broadcast-failures"><b>Примеры ошибок</b>{broadcastResult.details.map(item=><small key={item.telegram_id}>ID {item.telegram_id}: {item.reason}</small>)}</div>}
        </section>}
      </>}
      {!adminLoading && adminSection === "products" && <>
        <div className="admin-block-title"><h2><Plus size={18} /> {editingProductId ? "Редактировать товар" : "Добавить товар"}</h2>{editingProductId && <button type="button" className="icon-button" onClick={resetProductForm}>Отмена</button>}</div>
        <form className="admin-form" onSubmit={saveProduct}>
          <div className="simple-product-fields">
            <input required placeholder="Бренд · например Apple" value={productForm.brand} onChange={e => setProductForm({...productForm,brand:e.target.value})} />
            <input required placeholder="Модель · например iPhone 17 Pro" value={productForm.model} onChange={e => setProductForm({...productForm,model:e.target.value})} />
            <textarea placeholder="Краткое описание и характеристики" rows={4} value={productForm.description} onChange={e => setProductForm({...productForm,description:e.target.value})} /><label>Кто продаёт товар<select value={productForm.seller_type} onChange={e=>setProductForm({...productForm,seller_type:e.target.value as "store"|"user"})}><option value="store">Магазин AVERO</option><option value="user">От пользователя</option></select></label><small className="admin-hint">Товары от пользователей нельзя купить в рассрочку.</small><label>Состояние устройства<select value={productForm.condition} onChange={e => setProductForm({...productForm,condition:e.target.value,specifications:{...productForm.specifications,battery_health:e.target.value==="new"?"100":""}})}><option value="new">Новый</option><option value="used">Б/у</option></select></label><div className="spec-editor"><div className="simple-variant-title">Технические характеристики для сравнения</div><p>Заполняй только подтверждённые характеристики. Пустые поля покупателям будут показаны как «Не указано».</p><div className="spec-editor-grid">{([["Здоровье аккумулятора, %","battery_health",productForm.condition==="new"?"Для нового устройства — автоматически 100%":"Укажите фактическое значение: 70–100%"],["Процессор / чипсет","chipset","Например: Apple A19 Pro"],["CPU","cpu","Например: 6 ядер"],["Графика (GPU)","gpu","Например: 6-ядерный GPU"],["Экран","display","Например: 6.9 дюйма, 2868×1320"],["Тип экрана","display_tech","OLED / AMOLED / IPS"],["Частота обновления","refresh_rate","Например: 120 Гц"],["Основные камеры","rear_camera","Например: 48 + 48 + 48 Мп"],["Фронтальная камера","front_camera","Например: 18 Мп"],["Видеосъёмка","video","Например: 4K 60 fps"],["Батарея, мА·ч","battery_mah","Например: 5088"],["Проводная зарядка","charging","Например: 40 Вт"],["Беспроводная зарядка","wireless_charging","MagSafe / Qi2, мощность"],["Операционная система","os","Например: iOS 26"],["Защита","protection","Например: IP68"],["Вес, г","weight_g","Например: 233"],["Связь и интерфейсы","connectivity","5G, Wi-Fi, Bluetooth, NFC, USB-C"],["SIM","sim","Например: nano-SIM + eSIM"],["Дополнительно","extras","Стереодинамики, материалы корпуса и т. д."]] as [string,keyof ProductSpecs,string][]).map(([label,key,placeholder])=><label key={key}>{label}<input value={productForm.specifications[key]} placeholder={placeholder} onChange={e=>setProductForm({...productForm,specifications:{...productForm.specifications,[key]:e.target.value}})}/></label>)}</div></div>
            <label className="photo-upload-label">Фотографии товара (до 5)<input type="file" accept="image/jpeg,image/png,image/webp" multiple onChange={e => {const selected=Array.from(e.target.files || []);const current=editingProductId?adminProducts.find(p=>p.id===editingProductId):null;const existing=current?(current.gallery_images?.length || (current.image_url?1:0)):0;const available=Math.max(0,5-existing);if(selected.length>available){setAdminError(`Для этого товара можно добавить ещё ${available} фото (максимум 5 всего).`);e.target.value="";return;}setProductPhotoFiles(selected);setAdminError("");}} />{productPhotoFiles.length>0 && <small>Выбрано: {productPhotoFiles.length} · {productPhotoFiles.map(f=>f.name).join(", ")}</small>}<small>JPG, PNG или WEBP · до 8 МБ каждое. При редактировании новые фото добавятся к существующим.</small></label>
            <div className="simple-variant-title">Цена и комплектация</div>
            {productForm.variants.map((variant,index) => <div className="simple-variant-fields" key={index}>
              <input required placeholder="Цвет" value={variant.color} onChange={e => updateVariant(index,"color",e.target.value)} />
              <div className="form-grid three">
                <input required type="number" min="1" placeholder="Память, GB" value={variant.storage_gb} onChange={e => updateVariant(index,"storage_gb",e.target.value)} />
                <input required type="number" min="1" placeholder="RAM, GB" value={variant.ram_gb} onChange={e => updateVariant(index,"ram_gb",e.target.value)} />
                <input required type="number" min="1" placeholder="Цена, сум" value={variant.price_uzs} onChange={e => updateVariant(index,"price_uzs",e.target.value)} />
              </div>
            </div>)}
          </div>
          <button className="choose" disabled={productSaving}>{productSaving ? "Сохраняем…" : editingProductId ? "Сохранить изменения" : "Добавить в каталог"}</button>
        </form>
        <div className="admin-block-title"><h2>Мои товары · {adminProducts.length}</h2><span className="admin-hint">Нажми «Изменить», чтобы обновить карточку</span></div>
        <div className="admin-product-list">{adminProducts.map(p => <div className="admin-product" key={p.id}><div className="admin-product-thumb">{p.image_url ? <img src={p.image_url} alt="" loading="lazy" decoding="async" /> : <ImageIcon />}</div><div><b>{p.brand} {p.model}</b><small>{p.variants.length} вариантов · {p.seller_type === "user" ? "От пользователя" : "Магазин AVERO"} · {p.is_active ? "В каталоге" : "Скрыт"}</small></div><button className="icon-button" aria-label="Редактировать товар" onClick={() => editProduct(p)}>Изменить</button><button className={p.is_active ? "small-toggle active" : "small-toggle"} onClick={() => toggleProduct(p)}>{p.is_active ? "Скрыть" : "Показать"}</button><button type="button" className="small-toggle delete-product-button" disabled={deletingProductId===p.id} onClick={() => deleteProduct(p)}>{deletingProductId===p.id ? "Удаляем…" : "Удалить"}</button></div>)}</div>
      </>}
      {!adminLoading && adminSection === "discounts" && <>
        <div className="discounts-intro"><div className="discounts-icon"><Percent size={22}/></div><div><span className="statistics-kicker">AVERO · PROMOTIONS</span><h2>Управление скидками</h2><p>Установите процент для товара — скидка автоматически применится ко всем его цветам и вариантам памяти.</p></div></div>
        <div className="discounts-summary"><div><strong>{adminProducts.filter(p => (p.discount_percent || 0) > 0).length}</strong><span>Товаров со скидкой</span></div><div><strong>{adminProducts.length}</strong><span>Всего товаров</span></div></div>
        <div className="discount-product-list">{adminProducts.map(p => {
          const percent = Number(discountDrafts[p.id] ?? p.discount_percent ?? 0);
          const minPrice = Math.min(...p.variants.map(v => Number(v.price_uzs)).filter(Number.isFinite));
          const sale = Number.isFinite(minPrice) ? Math.round(minPrice * (100 - (p.discount_percent || 0)) / 100) : 0;
          return <article className="discount-product" key={p.id}>
            <div className="discount-product-top"><div className="discount-product-thumb">{p.image_url ? <img src={p.image_url} alt="" loading="lazy"/> : <Smartphone size={24}/>}</div><div className="discount-product-name"><b>{p.brand} {p.model}</b><small>{p.variants.length} вариантов · {p.is_active ? "В каталоге" : "Скрыт"}</small></div><span className={p.discount_percent ? "discount-status on" : "discount-status"}>{p.discount_percent ? `−${p.discount_percent}%` : "Без скидки"}</span></div>
            <div className="discount-product-prices">{p.is_featured && <span className="top-product-tag"><Star size={11} fill="currentColor"/> В ТОПЕ</span>}{p.discount_percent ? <><del>{displayMoney(minPrice)}</del><strong>{displayMoney(sale)}</strong><small>Минимальная цена после скидки</small></> : <><strong>{displayMoney(minPrice)}</strong><small>Текущая минимальная цена</small></>}</div>
            <div className="featured-control"><span><Star size={14}/> Закрепить товар в топе каталога</span><button type="button" className={p.is_featured?"feature-toggle active":"feature-toggle"} disabled={featuredSavingId===p.id} onClick={()=>toggleFeatured(p)}>{featuredSavingId===p.id?"…":p.is_featured?"В топе ✓":"В топ"}</button></div><div className="discount-control"><label>Размер скидки</label><div className="discount-input-wrap"><input type="number" inputMode="numeric" min="0" max="90" step="1" value={discountDrafts[p.id] ?? String(p.discount_percent || 0)} onChange={e => setDiscountDrafts(current => ({...current,[p.id]:e.target.value}))}/><span>%</span></div><button className="discount-save" disabled={discountSavingId === p.id || percent < 0 || percent > 90 || !Number.isInteger(percent)} onClick={() => saveProductDiscount(p)}>{discountSavingId === p.id ? "Сохраняем…" : "Применить скидку"}</button></div>
            <small className="discount-footnote">0% — отключить скидку. Максимум 90%.</small>
          </article>;
        })}</div>
      </>}
      {!adminLoading && adminSection === "settings" && <>
        <div className="admin-block-title"><h2>Кнопки Telegram-бота</h2></div>
        <form className="admin-form" onSubmit={saveBotSettings}>
          <label className="bot-setting-label">Ссылка для кнопки «Продать телефон»</label>
          <input type="url" placeholder="https://example.com/sell-phone" value={botSettings.sell_phone_url} onChange={e => setBotSettings({...botSettings, sell_phone_url:e.target.value})} />
          <small className="admin-hint">Укажи полную ссылку с https://. Она будет открываться при нажатии на кнопку.</small>
          <label className="bot-setting-label">Telegram username поддержки</label>
          <input type="text" placeholder="username без @" value={botSettings.support_username} onChange={e => setBotSettings({...botSettings, support_username:e.target.value.replace(/^@/, "")})} />
          <small className="admin-hint">Например: avero_support. Бот сформирует ссылку https://t.me/avero_support.</small>
          <div className="broadcast-divider"/><div className="admin-block-title"><h3>Главная страница магазина</h3></div><label className="bot-setting-label">Заголовок баннера</label><input maxLength={70} value={botSettings.hero_title} onChange={e=>setBotSettings({...botSettings,hero_title:e.target.value})}/><label className="bot-setting-label">Подзаголовок</label><input maxLength={120} value={botSettings.hero_subtitle} onChange={e=>setBotSettings({...botSettings,hero_subtitle:e.target.value})}/><label className="bot-setting-label">Объявление над каталогом</label><textarea rows={3} maxLength={180} value={botSettings.announcement_text} onChange={e=>setBotSettings({...botSettings,announcement_text:e.target.value})}/><button className="choose" disabled={settingsSaving}>{settingsSaving ? "Сохраняем…" : "Сохранить настройки магазина"}</button>
        </form>
      </>}
      {!adminLoading && adminSection === "orders" && <><div className="admin-block-title"><h2>Все заказы · {adminOrders.length}</h2><button className="icon-button" onClick={loadAdmin}><RefreshCw size={16} /></button></div><div className="admin-order-filters"><input value={adminOrderSearch} onChange={e=>setAdminOrderSearch(e.target.value)} placeholder="Поиск по номеру, клиенту или телефону"/><select value={adminOrderFilter} onChange={e=>setAdminOrderFilter(e.target.value)}><option value="all">Все статусы</option><option value="unpaid">Не оплачены</option><option value="assembling">Собираются</option><option value="courier">У курьера</option><option value="delivered">Доставлены</option><option value="cancelled">Отменены</option></select></div>{adminOrders.length ? <div className="order-list">{adminOrders.filter(o=>(("#"+o.id+" "+o.customer+" "+o.phone+" "+o.model).toLowerCase().includes(adminOrderSearch.toLowerCase())) && (adminOrderFilter==="all" || (adminOrderFilter==="unpaid" ? o.payment_status!=="paid" : o.status===adminOrderFilter))).map(o => <div className="admin-order-entry" key={o.id}>{orderCard(o,true)}<div className="admin-customer">{o.customer} · {o.phone}<br />{o.address}</div></div>)}</div> : <div className="empty-state">Заказов пока нет.</div>}</>}
      {!adminLoading && adminSection === "applications" && <><div className="admin-block-title"><h2>Заявки · {applications.length}</h2></div>{applications.length ? <div className="application-list">{applications.map(a => <article className="application-card" key={a.id}><div className="order-top"><b>ЗАЯВКА #{a.id}</b><span className={`status ${statusClass(a.status)}`}>{statusText(a.status, lang)}</span></div><h3>{a.customer}</h3><p>{a.username ? <a href={`https://t.me/${a.username}`} target="_blank" rel="noreferrer">@{a.username}</a> : a.telegram_id ? <a href={`tg://user?id=${a.telegram_id}`}>Открыть Telegram · ID {a.telegram_id}</a> : "Telegram-профиль не найден"} · {a.phone}</p><p>{a.product} · {a.color} · {a.storage_gb} GB / RAM {a.ram_gb} GB · {a.term_months} месяцев</p><p>{a.address}</p><div className="document-actions">{a.passport_front_uploaded ? <button onClick={() => downloadPassport(a.id,"front")}>Открыть фото паспорта</button> : <span>Лицевая сторона не загружена</span>}</div>{a.status === "pending" && !a.passport_front_uploaded ? <p className="document-waiting">Для решения нужна лицевая сторона паспорта.</p> : null}{a.status === "pending" && a.passport_front_uploaded ? <><input className="down-payment" type="number" min="1" placeholder="Первоначальный взнос, UZS" value={downPayments[a.id] || ""} onChange={e => setDownPayments({...downPayments,[a.id]:e.target.value})} /><div className="decision-actions"><button onClick={() => decideApplication(a.id,"approved")}><Check size={15} />Одобрить</button><button onClick={() => decideApplication(a.id,"rejected")}><Ban size={15} />Отклонить</button></div></> : a.down_payment_uzs && <strong>Первоначальный взнос: {displayMoney(a.down_payment_uzs)}</strong>}</article>)}</div> : <div className="empty-state">Заявок на рассрочку пока нет.</div>}</>}
    </section>}

    {showCompare && <div className="overlay" onClick={() => setShowCompare(false)}><section className="checkout compare-modal" onClick={e=>e.stopPropagation()}><button className="modal-close" onClick={()=>setShowCompare(false)}><X/></button><small>AVERO SMART CHOICE</small><h2>{tx("Сравнение смартфонов","Smartfonlarni taqqoslash")}</h2>{comparedProducts.length < 2 ? <p>{tx("Добавьте ещё один смартфон в сравнение.","Taqqoslash uchun yana bitta smartfon qoʻshing.")}</p> : <div className="compare-table"><div className="compare-row"><b>{tx("Параметр","Xususiyat")}</b>{comparedProducts.map(p=><b key={p.id}>{p.brand} {p.model}</b>)}</div>{([[tx("Цена от","Narxi"),(p:Product)=>displayMoney(Math.min(...p.variants.map(v=>Number(v.price_uzs))))],[tx("Состояние","Holati"),(p:Product)=>p.condition==="used"?tx("Б/у","Ishlatilgan"):tx("Новый","Yangi")],[tx("Здоровье аккумулятора","Batareya holati"),(p:Product)=>p.condition==="new"?"100%":(p.specifications?.battery_health ? `${p.specifications.battery_health}%` : tx("Не указано","Koʻrsatilmagan"))],[tx("Цвета","Ranglar"),(p:Product)=>Array.from(new Set(p.variants.map(v=>v.color))).join(", ")],[tx("Память","Xotira"),(p:Product)=>Array.from(new Set(p.variants.map(v=>v.storage_gb))).sort((a,b)=>a-b).map(v=>v+" GB").join(", ")],[tx("ОЗУ","Operativ xotira"),(p:Product)=>Array.from(new Set(p.variants.map(v=>v.ram_gb))).sort((a,b)=>a-b).map(v=>v+" GB").join(", ")]] as [string,(p:Product)=>string][]).map(([label,value])=><div className="compare-row" key={label}><span>{label}</span>{comparedProducts.map(p=><span key={p.id}>{value(p)}</span>)}</div>)}{compareGroups.map(group=><div className="compare-group" key={group.title}><div className="compare-group-title">{group.title}</div>{group.rows.map(([label,key])=><div className="compare-row" key={key}><span>{label}</span>{comparedProducts.map(p=><span key={p.id}>{p.specifications?.[key]?.trim() || tx("Не указано","Koʻrsatilmagan")}</span>)}</div>)}</div>)}</div>}</section></div>}
    {passportPreview && <div className="overlay" onClick={closePassportPreview}><section className="checkout passport-preview" onClick={e => e.stopPropagation()}><button className="modal-close" onClick={closePassportPreview}><X /></button><small>{tx("AVERO · ЗАЩИЩЁННЫЙ ДОКУМЕНТ","AVERO · HIMOYALANGAN HUJJAT")}</small><h2>{tx("Паспорт · заявка","Pasport · ariza")} #{passportPreview.id}</h2><img src={passportPreview.url} alt={tx("Лицевая сторона паспорта","Pasportning old tomoni")} /><a className="choose" href={passportPreview.url} download={passportPreview.filename}>{tx("Скачать изображение","Rasmni yuklab olish")}</a></section></div>}

    {chosen && <div className="overlay" onClick={() => setChosen(null)}><section className="checkout" onClick={e => e.stopPropagation()}>
      <button className="modal-close" onClick={() => setChosen(null)}><X /></button><small>AVERO CHECKOUT</small><h2>{chosen.brand} {chosen.model}</h2><div className="detail-gallery"><div className="detail-gallery-track" style={{transform:`translateX(-${chosenImageIndex*100}%)`}}>{chosenImages.slice(0,5).map((url,index)=><div className="gallery-slide detail-slide" key={`${url}-${index}`}><img className="gallery-main" src={optimizedImage(url,760)} alt={`${chosen.brand} ${chosen.model} · ${index+1}`} loading={index===chosenImageIndex?"eager":"lazy"} decoding="async" onClick={()=>{setPhotoZoom({scale:1,x:0,y:0});setLightboxOpen(true)}} role="button" tabIndex={0} onKeyDown={e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();setPhotoZoom({scale:1,x:0,y:0});setLightboxOpen(true)}}} /></div>)}</div>{chosenImages.length>1 && <><button type="button" className="gallery-arrow gallery-prev" onClick={()=>setChosenImageIndex(i=>(i-1+chosenImages.length)%chosenImages.length)} aria-label="Предыдущее фото"><ChevronLeft size={20}/></button><button type="button" className="gallery-arrow gallery-next" onClick={()=>setChosenImageIndex(i=>(i+1)%chosenImages.length)} aria-label="Следующее фото"><ChevronRight size={20}/></button><div className="gallery-pagination">{chosenImages.map((_,i)=><button type="button" key={i} className={i===chosenImageIndex?"active":""} onClick={()=>setChosenImageIndex(i)} aria-label={`Фото ${i+1}`}/>)}</div><span className="gallery-count">{chosenImageIndex+1} / {chosenImages.length}</span></>}</div>{(chosen.discount_percent || 0) > 0 && <div className="detail-discount"><span>−{chosen.discount_percent}%</span><div><b>Специальная цена AVERO</b><small>Скидка уже учтена в стоимости выбранной комплектации.</small></div></div>}<div className="detail-color-swatches" aria-label={tx("Выберите цвет","Rangni tanlang")}>{chosenColors.map((color, index) => <button type="button" key={color} className={currentColor === color ? "active" : ""} onClick={() => selectColor(color)} aria-label={`${tx("Выбрать цвет","Rangni tanlang")} ${color}`} title={color}><span className="detail-color-dot" style={{ backgroundColor: colorHex(color) }} /></button>)}</div><p className="product-description">{localizedDescription(chosen.description, chosen.condition, chosen.brand, chosen.model)}</p>
      <div className="mode-switch"><button className={mode === "order" ? "active" : ""} onClick={() => setMode("order")}>{t.order}</button>{(chosen.seller_type || "store") === "store" && <button className={mode === "installment" ? "active" : ""} onClick={() => setMode("installment")}>{t.plan}</button>}</div>{chosen.seller_type === "user" && <div className="seller-notice">{tx("Этот смартфон продаёт пользователь. Покупка доступна только обычным способом, без рассрочки.","Bu smartfon foydalanuvchi tomonidan sotilmoqda. Faqat oddiy xarid mavjud, muddatli toʻlov yoʻq.")}</div>}{mode === "installment" && <div className="installment-estimate"><b>{tx("Предварительный расчёт","Dastlabki hisob-kitob")}</b><span>{tx("Первоначальный взнос 10%:","Boshlangʻich toʻlov 10%:")} {displayMoney(discountedPrice(chosen.variants.find(v=>v.id===variantId)?.price_uzs||0, chosen)*0.1)}</span><strong>{displayMoney(discountedPrice(chosen.variants.find(v=>v.id===variantId)?.price_uzs||0, chosen)*0.9/12)} / {tx("месяц","oy")} × 12</strong><small>{tx("Ориентировочно. Итоговые условия подтверждает администратор.","Taxminiy hisob. Yakuniy shartlarni administrator tasdiqlaydi.")}</small></div>}
      <label>{ui.memory}</label><select value={variantId} onChange={e => setVariantId(Number(e.target.value))}>{variantsForColor.map(v => <option value={v.id} key={v.id}>{v.storage_gb} GB · {v.ram_gb} GB RAM · {displayMoney(discountedPrice(v.price_uzs, chosen))}</option>)}</select>
      <form onSubmit={submitCheckout}><input required minLength={2} value={name} onChange={e => setName(e.target.value)} placeholder={t.name} /><input required minLength={7} value={phone} onChange={e => setPhone(e.target.value)} placeholder={t.phone} /><textarea required minLength={5} value={address} onChange={e => setAddress(e.target.value)} placeholder={t.address} />{mode === "installment" && <div className="passport-fields"><label>{ui.passport}<input required type="file" accept="image/jpeg,image/png,image/webp" onChange={e => setPassportFront(e.target.files?.[0] || null)} /></label>{passportFront && <small>{passportFront.name}</small>}<label className="privacy-consent"><input required type="checkbox" checked={passportConsent} onChange={e => setPassportConsent(e.target.checked)} />{ui.consent}</label><p>{ui.privacy}</p></div>}<button className="choose" disabled={busy}>{busy ? ui.sending : ui.send}</button></form>{notice && <p className="notice">{notice}</p>}
    </section></div>}

    {lightboxOpen && chosen && chosenImages.length > 0 && <div className="photo-lightbox" onClick={()=>setLightboxOpen(false)} role="dialog" aria-modal="true" aria-label={`Фото ${chosen.brand} ${chosen.model}`}><button type="button" className="lightbox-close" onClick={()=>{setLightboxOpen(false);setPhotoZoom({scale:1,x:0,y:0})}} aria-label="Закрыть"><X size={22}/></button><button type="button" className="lightbox-arrow lightbox-prev" onClick={e=>{e.stopPropagation();setPhotoZoom({scale:1,x:0,y:0});setChosenImageIndex(i=>(i-1+chosenImages.length)%chosenImages.length)}} aria-label="Предыдущее фото"><ChevronLeft size={28}/></button><div className="lightbox-image-wrap" onClick={e=>e.stopPropagation()} onTouchStart={e=>{if(e.touches.length===2){e.preventDefault();const a=e.touches[0],b=e.touches[1];const dx=b.clientX-a.clientX,dy=b.clientY-a.clientY;photoTouchRef.current={...photoTouchRef.current,distance:Math.hypot(dx,dy),scale:photoZoom.scale,centerX:(a.clientX+b.clientX)/2,centerY:(a.clientY+b.clientY)/2,x:photoZoom.x,y:photoZoom.y};}else if(e.touches.length===1){photoTouchRef.current.lastX=e.touches[0].clientX;photoTouchRef.current.lastY=e.touches[0].clientY;}}} onTouchMove={e=>{if(e.touches.length===2){e.preventDefault();const a=e.touches[0],b=e.touches[1],dx=b.clientX-a.clientX,dy=b.clientY-a.clientY;const start=photoTouchRef.current;const scale=Math.max(1,Math.min(5,start.scale*(Math.hypot(dx,dy)/(start.distance||1))));const cx=(a.clientX+b.clientX)/2,cy=(a.clientY+b.clientY)/2;setPhotoZoom({scale,x:start.x+(cx-start.centerX),y:start.y+(cy-start.centerY)});}else if(e.touches.length===1&&photoZoom.scale>1){e.preventDefault();const t=e.touches[0],start=photoTouchRef.current;setPhotoZoom(z=>({...z,x:z.x+t.clientX-start.lastX,y:z.y+t.clientY-start.lastY}));start.lastX=t.clientX;start.lastY=t.clientY;}}} onTouchEnd={e=>{if(e.touches.length===0){photoTouchRef.current.distance=0;}else if(e.touches.length===1){photoTouchRef.current.lastX=e.touches[0].clientX;photoTouchRef.current.lastY=e.touches[0].clientY;}}}><img className="lightbox-image" style={{transform:`translate3d(${photoZoom.x}px,${photoZoom.y}px,0) scale(${photoZoom.scale})`}} src={optimizedImage(chosenImages[chosenImageIndex],1600)} alt={`${chosen.brand} ${chosen.model} · фото ${chosenImageIndex+1}`} draggable={false}/><span className="lightbox-counter">{chosenImageIndex+1} / {chosenImages.length}</span>{photoZoom.scale>1 && <button type="button" className="lightbox-reset" onClick={e=>{e.stopPropagation();setPhotoZoom({scale:1,x:0,y:0})}}>Сбросить масштаб</button>}</div><button type="button" className="lightbox-arrow lightbox-next" onClick={e=>{e.stopPropagation();setPhotoZoom({scale:1,x:0,y:0});setChosenImageIndex(i=>(i+1)%chosenImages.length)}} aria-label="Следующее фото"><ChevronRight size={28}/></button></div>}

    <nav>
      <button className={tab === "home" ? "selected" : ""} onClick={() => setTab("home")}><Home /><span>{t.home}</span></button>
      <button className={tab === "install" ? "selected" : ""} onClick={() => setTab("install")}><CreditCard /><span>{t.install}</span></button>
      <button className={tab === "orders" ? "selected" : ""} onClick={() => setTab("orders")}><Package /><span>{t.orders}</span></button>
      {isAdmin && <button className={tab === "admin" ? "selected admin-nav" : "admin-nav"} onClick={() => setTab("admin")}><ShieldCheck /><span>{t.admin}</span></button>}
    </nav>
  </div>;
}
