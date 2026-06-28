from django.utils import translation


SUPPORTED_LOCALES = ('en', 'ar')
DEFAULT_LOCALE = 'en'


def resolve_locale(request) -> str:
    """Resolve locale from ?lang=, Accept-Language, or default."""
    query_lang = request.GET.get('lang', '').strip().lower()
    if query_lang in SUPPORTED_LOCALES:
        return query_lang

    accept = request.META.get('HTTP_ACCEPT_LANGUAGE', '')
    for part in accept.split(','):
        code = part.split(';')[0].strip().lower()
        if code.startswith('ar'):
            return 'ar'
        if code.startswith('en'):
            return 'en'

    return DEFAULT_LOCALE


def activate_request_locale(request) -> str:
    locale = resolve_locale(request)
    translation.activate(locale)
    request.LANGUAGE_CODE = locale
    return locale


def localized_value(obj, field_en: str, field_ar: str, locale: str):
    if locale == 'ar':
        value = getattr(obj, field_ar, None)
        if value:
            return value
    return getattr(obj, field_en, '')


def localized_fields(obj, mapping: dict[str, str], locale: str) -> dict[str, str]:
    """mapping: output_key -> english_field_name (arabic = name_ar pattern)"""
    result = {}
    for output_key, en_field in mapping.items():
        ar_field = f'{en_field}_ar' if not en_field.endswith('_ar') else en_field
        if not en_field.endswith('_ar'):
            ar_field = en_field.replace('name', 'name_ar') if en_field == 'name' else f'{en_field}_ar'
        # simpler: expect name/name_ar, shop_name/shop_name_ar
        if en_field == 'name':
            ar_field = 'name_ar'
        elif en_field == 'shop_name':
            ar_field = 'shop_name_ar'
        else:
            ar_field = f'{en_field}_ar'

        result[output_key] = localized_value(obj, en_field, ar_field, locale)
    return result
