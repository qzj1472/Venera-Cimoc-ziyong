class NaverWebtoonKorean extends ComicSource {
    name = "NAVER WEBTOON 韩文原文";
    key = "naver_webtoon_ko";
    version = "1.0.0";
    minAppVersion = "1.6.3";
    url = "https://raw.githubusercontent.com/qzj1472/Venera-Cimoc-ziyong/main/venera/scripts/naver_webtoon_ko.js";
    baseUrl = "https://comic.naver.com";

    async json(path) {
        const response = await Network.get(this.baseUrl + path, { Referer: this.baseUrl + "/", Accept: "application/json" });
        if (response?.status !== 200) throw new Error("NAVER 接口连接失败，请检查访问线路");
        const result = JSON.parse(response.body);
        if (!result || typeof result !== "object") throw new Error("NAVER 返回结构已变化");
        return result;
    }

    id(value) {
        const id = String(value);
        if (!/^\d{1,12}$/.test(id)) throw new Error("NAVER 作品或章节编号无效");
        return id;
    }

    async titles() {
        const result = await this.json("/api/webtoon/titlelist/weekday?week=all&order=update");
        if (!result.titleListMap || typeof result.titleListMap !== "object") throw new Error("NAVER 作品清单缺失");
        const unique = new Map();
        for (const rows of Object.values(result.titleListMap)) {
            if (!Array.isArray(rows)) continue;
            for (const row of rows) {
                if (row.adult !== false || !row.titleId || !row.titleName) continue;
                unique.set(String(row.titleId), row);
            }
        }
        return [...unique.values()];
    }

    async list(keyword, page) {
        const query = String(keyword || "").trim().toLowerCase();
        const rows = (await this.titles()).filter(row => (row.titleName + " " + row.author + " " + row.titleId).toLowerCase().includes(query));
        return {
            comics: rows.slice((page - 1) * 30, page * 30).map(row => new Comic({ id: String(row.titleId), title: row.titleName, cover: row.thumbnailUrl, subtitle: row.author || "" })),
            maxPage: Math.max(1, Math.ceil(rows.length / 30)),
        };
    }

    explore = [{ title: this.name, type: "multiPageComicList", load: page => this.list("", page) }];
    search = { load: (keyword, _options, page) => this.list(keyword, page) };

    async chapterRows(id) {
        const rows = [];
        let total = 0;
        for (let page = 1; page <= 100; page++) {
            const result = await this.json("/api/article/list?titleId=" + this.id(id) + "&page=" + page);
            if (!Array.isArray(result.articleList) || Number(result.titleId) !== Number(id)) throw new Error("NAVER 章节清单格式已变化");
            if (page === 1) {
                total = Number(result.totalCount);
                if (!Number.isFinite(total) || total < 1) throw new Error("NAVER 没有公开章节");
            }
            rows.push(...result.articleList);
            if (rows.length >= total) return rows;
            if (!result.articleList.length) throw new Error("NAVER 章节清单不完整");
        }
        throw new Error("NAVER 章节分页超出安全上限");
    }

    comic = {
        loadInfo: async id => {
            this.id(id);
            const row = (await this.titles()).find(item => String(item.titleId) === String(id));
            if (!row) throw new Error("作品未列在当前公开非成人目录中");
            const chapters = {};
            const rows = await this.chapterRows(id);
            for (const chapter of rows.slice().reverse()) {
                if (chapter.charge !== false || chapter.thumbnailLock === true) continue;
                const key = "ep_" + this.id(chapter.no);
                if (chapters[key]) continue;
                chapters[key] = chapter.subtitle || "第 " + chapter.no + " 话";
            }
            if (!Object.keys(chapters).length) throw new Error("当前没有无需登录的公开章节");
            return new ComicDetails({ title: row.titleName, cover: row.thumbnailUrl, description: "NAVER WEBTOON 韩文原文；仅列出公开免费章节。", tags: { 作者: [row.author || ""] }, chapters, url: this.baseUrl + "/webtoon/list?titleId=" + id });
        },
        loadEp: async (id, ep) => {
            const no = this.id(String(ep).replace(/^ep_/, ""));
            const route = this.baseUrl + "/webtoon/detail?titleId=" + this.id(id) + "&no=" + no;
            const response = await Network.get(route, { Referer: this.baseUrl + "/" });
            if (response?.status !== 200) throw new Error("NAVER 阅读页连接失败");
            const document = new HtmlDocument(response.body);
            try {
                const images = document.querySelectorAll('.wt_viewer img[id^="content_image_"]').map(node => node.attributes.src).filter(url => /^https:\/\/image-comic\.pstatic\.net\//.test(url));
                if (!images.length) throw new Error("未返回公开正文图片，可能需要账号或地区权限");
                return { images };
            } finally {
                document.dispose();
            }
        },
        onImageLoad: url => ({ url, headers: { Referer: this.baseUrl + "/" } }),
        onThumbnailLoad: url => ({ url, headers: { Referer: this.baseUrl + "/" } }),
    };
}
