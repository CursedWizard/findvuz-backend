import secrets
from typing import Literal, Mapping
from base64 import b64encode
from collections import OrderedDict
from hashlib import sha256
from hmac import HMAC
from urllib.parse import urlencode
from pathlib import Path
import re

version_literal = Literal["main", "v2_test"]

availabel_templates: dict[version_literal, str] = {
    "main": "",
    "v2_test": "",
}

def init_templates():
    for key in availabel_templates.keys():
        html_path = Path(f"./universities/templates/{key}")
        if not html_path.is_dir():
            print(f"Directory not found: \"{html_path}\" ")
            continue
        with open(html_path / "index.html", "r") as input:
            availabel_templates[key] = input.read()

init_templates()


def html_inject(map: Mapping[str, str], build_v: version_literal):
    """Inject into html specified dictionary of values"""
    final_html = "<script>"

    for key in map.keys():
        final_html += f"window.frostgem_{key} = \"{map[key]}\";"

    
    return final_html + "</script>" + availabel_templates[build_v]


def get_bits(number: int):
    """Get array of bits of specified number"""
    count = 1
    bits_array = []
    while number != 0:
        cur = number & 1
        if cur:
            bits_array.append(1 << (count - 1))
        count += 1
        number = number >> 1

    return bits_array

def to_camel_case(snake_str):
    components = snake_str.split("_")
    # We capitalize the first letter of each component except the first one
    # with the 'capitalize' method and join them together.
    return components[0] + "".join(x.capitalize() if x else "_" for x in components[1:])

def is_valid(*, query: dict, secret: str) -> bool:
    """
    Check VK Apps signature
    @refernce https://vk.com/dev/vk_apps_docs3
    """
    if query.get("sign", None) is None:
        return False

    vk_subset = OrderedDict(
        sorted(x for x in query.items() if x[0][:3] == "vk_"))
    hash_code = b64encode(
        HMAC(secret.encode(), urlencode(
                vk_subset,
                doseq=True).encode(),
            sha256).digest())
    decoded_hash_code = hash_code.decode(
        'utf-8')[:-1].replace('+', '-').replace('/', '_')
    return query["sign"] == decoded_hash_code

def clean_text(text: str):
    emoji_pattern = re.compile("["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map symbols
            u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
                               "]+", flags=re.UNICODE)
    return emoji_pattern.sub(r'', text).strip() # no emoji

def make_token():
    """
    Creates a cryptographically-secure, URL-safe string
    """
    return secrets.token_urlsafe(16)
