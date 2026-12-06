"""
title: Lintech Durum
author: lintech
version: 0.1
description: Lintech OS ve canli sitelerin salt okuma durum ozeti (saglik, Sef router modelleri).
"""
import os
import re
import time
import urllib.request


def _get(url, token=None, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "lintech-chat-durum"})
    if token:
        req.add_header("Authorization", "Bearer " + token)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(4000).decode("utf-8", "replace")
            return r.status, int((time.time() - t0) * 1000), body
    except urllib.error.HTTPError as e:
        return e.code, int((time.time() - t0) * 1000), ""
    except Exception as e:
        return 0, int((time.time() - t0) * 1000), str(e)[:80]


class Tools:
    def __init__(self):
        self.base = os.environ.get("OS_API_BASE", "https://os.gomm.bot")
        self.token = os.environ.get("OS_STATUS_TOKEN") or os.environ.get("OPENAI_API_KEY")
        self.sites = {
            "os.gomm.bot": "https://os.gomm.bot/api/health",
            "chaoly.gomm.bot": "https://chaoly.gomm.bot/",
            "apexion.gomm.bot": "https://apexion.gomm.bot/",
            "rivals.gomm.bot": "https://rivals.gomm.bot/",
            "fryway.gomm.bot": "https://fryway.gomm.bot/",
        }

    def lintech_durum(self) -> str:
        """
        Lintech OS (Sef) ve canli sitelerin guncel saglik ozetini getirir (salt okuma).
        Sahip "durum ne", "canli mi", "sistem calisiyor mu" dediginde kullan.
        :return: Site, HTTP kodu, gecikme ve Sef router modelleri.
        """
        rows = []
        for ad, url in self.sites.items():
            kod, ms, _ = _get(url)
            rows.append("%s: %s (%d ms)" % (ad, "ok" if 200 <= kod < 400 else "SORUN kod=%s" % kod, ms))
        kod, ms, body = _get(self.base + "/api/ai/v1/models", self.token)
        modeller = ""
        if kod == 200:
            modeller = ", ".join(re.findall(r'"id":"([^"]+)"', body)[:12])
        rows.append("Sef router: %s (%d ms) %s" % ("ok" if kod == 200 else "SORUN kod=%s" % kod, ms, modeller))
        return "\n".join(rows)

    def surum_ozeti(self) -> str:
        """
        Bilinen canli surum ozetini ve guncel durum belgesini hatirlatir. Is listesi icin OS salt okuma jetonu gerekir (henuz bagli degil).
        :return: Kisa metin.
        """
        return ("Surum bilgisi guncel-durum.md bilgi tabaninda. Canli is listesi (takilan/calisan isler) icin OS tarafinda "
                "salt okuma jetonu (OS_STATUS_TOKEN) henuz bagli degil; simdilik yalnizca saglik ozeti verilebiliyor.")
