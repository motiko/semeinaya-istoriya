#!/usr/bin/env python3
"""Памятные даты: пересобрать список в daty/index.html: python3 -I scripts/daty.py

Чтобы добавить дату, внести строку в ROWS и запустить скрипт: еврейскую дату он считает сам.
Вид: "s" смерть, "r" рождение, "b" брак, "e" событие.
Стиль: "os" — день по старому стилю, "ns" — по новому, "?" — в источнике не сказано
(тогда день принят за новый стиль, а дата для старого стиля названа рядом).
Еврейская дата, записанная в самом документе, указана в CHECK: при расхождении скрипт остановится.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "daty", "index.html")
E, K, F = "../eisurowicz/", "../korets/", "../fleitman/istochniki.html#fleitman-"
EP, KP = E + "persony.html#", K + "persony/#"
MK = "https://moisey.koretz.space/"
NET = ("из сети, источник уточняется", "from the internet, source being established", "מן הרשת, המקור בבירור")
METR = ("метрика", "metric record", "רישום מטריקה")
CARD = ("карточка", "card", "כרטיס")
PLATE = ("плита", "memorial plaque", "לוח הזיכרון")
LIFE = ("«Жизнь»", "“Life”", "«חיים»")
STONE = ("плита", "gravestone", "מצבה")
EI, KO, FL, DR = "eisurovich", "korets", "fleitman", "dreiden"
TZ, SA, GE, MI, ST = "tsitsevich", "sabgir", "gelman", "minikes", "strashun"
LSIG = ("указатель LitvakSIG", "the LitvakSIG index", "מפתח LitvakSIG")
LORE = ("семейное предание", "family tradition", "מסורת משפחתית")
BOTH = EI + " " + KO

# вид, семьи, (год, месяц, день), стиль, адрес человека, имя, текст, источник, адрес источника
ROWS = [
 ("s", EI, (1909,8,28), "os", EP+"lipman", ("Липман Эйсурович","Lipman Eisurovich","ליפמן אייסורוביץ׳"), ("умер в Севастополе","died in Sevastopol","נפטר בסבסטופול"), ("семейный список","family list","רשימה משפחתית"), E+"dokumenty/semeinyi-spisok-1909-sevastopol.html"),
 ("e", EI, (1905,7,17), "os", EP+"iosif", ("Иосиф Эйсурович","Iosif Eisurovich","יוסף אייסורוביץ׳"), ("арестован за пропаганду среди солдат и матросов Кронштадта","arrested for propaganda among the soldiers and sailors of Kronstadt","נעצר בשל תעמולה בקרב חיילי קרונשטט ומלחיה"), ("«Красная летопись»","“Krasnaya Letopis”","«קרסנאיה לטופיס»"), E+"istochniki.html#letopis-1925"),
 ("s", EI, (1906,1,2), "os", EP+"iosif", ("Иосиф Эйсурович","Iosif Eisurovich","יוסף אייסורוביץ׳"), ("умер в Петербурге, ему был 21 год","died in Petersburg, aged 21","נפטר בפטרבורג, בן 21"), METR, E+"istochniki.html#smert-iosifa"),
 ("r", EI, (1881,11,23), "os", EP+"boris", ("Борис Эйсурович","Boris Eisurovich","בוריס אייסורוביץ׳"), ("родился","was born","נולד"), ("матрикул Бернского университета","Bern University register","ספר הרישום של אוניברסיטת ברן"), E+"dokumenty/matrikul-bern-1904.html"),
 ("s", EI, (1953,5,24), "ns", EP+"boris", ("Борис Эйсурович","Boris Eisurovich","בוריס אייסורוביץ׳"), ("умер в Нью-Йорке","died in New York","נפטר בניו יורק"), ("бюллетень ORT","ORT bulletin","ביטאון אורט"), E+"dokumenty/ort-1953.html"),
 ("r", EI, (1883,7,29), "os", EP+"feyga-beyla", ("Фейга-Бейла Эйсурович","Feiga-Beila Eisurovich","פייגה-ביילה אייסורוביץ׳"), ("родилась","was born","נולדה"), METR, E+"istochniki.html#brak-feygi-1912"),
 ("b", EI, (1912,2,7), "os", EP+"feyga-beyla", ("Фейга-Бейла Эйсурович","Feiga-Beila Eisurovich","פייגה-ביילה אייסורוביץ׳"), ("и Абрам Бухштаб поженились в Москве","and Abram Bukhshtab were married in Moscow","ואברם בוכשטאב נישאו במוסקבה"), METR, E+"istochniki.html#brak-feygi-1912"),
 ("r", EI, (1912,8,30), "os", EP+"feyga-beyla", ("Берта Бухштаб","Berta Bukhshtab","ברטה בוכשטאב"), ("дочь Фейги-Бейлы Эйсурович, родилась в Москве","daughter of Feiga-Beila Eisurovich, was born in Moscow","בתה של פייגה-ביילה אייסורוביץ׳, נולדה במוסקבה"), METR, E+"istochniki.html#rozhdenie-berty-1912"),
 ("r", EI, (1902,11,15), "os", EP+"genrieta", ("Генриэта, дочь Михаила","Genrieta, daughter of Mikhail","הנריאטה, בת מיכאיל"), ("родилась в Симферополе","was born in Simferopol","נולדה בסימפרופול"), METR, E+"dokumenty/metrika-1902-simferopol.html"),
 ("r", EI, (1904,9,4), "os", EP+"lev", ("Лев, сын Михаила","Lev, son of Mikhail","לב, בנו של מיכאיל"), ("родился в Симферополе","was born in Simferopol","נולד בסימפרופול"), METR, E+"dokumenty/metrika-1904-simferopol-lev.html"),
 ("r", EI, (1915,1,7), "?", EP+"grisha", ("Гриша, сын Михаила","Grisha, son of Mikhail","גרישה, בנו של מיכאיל"), ("родился в Мелитополе","was born in Melitopol","נולד במליטופול"), ("база социального страхования США","US Social Security index","מאגר הביטוח הלאומי של ארה״ב"), E+"istochniki.html#ssa-numident"),
 ("s", EI, (1990,12,3), "ns", EP+"grisha", ("Гриша, сын Михаила","Grisha, son of Mikhail","גרישה, בנו של מיכאיל"), ("умер в Нью-Йорке","died in New York","נפטר בניו יורק"), ("дерево «Осьмак Web Site», MyHeritage","family tree “Осьмак Web Site”, MyHeritage","אילן היוחסין «Осьмак Web Site», MyHeritage"), E+"mikhail.html#analiz"),
 ("r", EI, (1919,11,14), "ns", EP+"frida", ("Фрида, жена Гриши","Frida, wife of Grisha","פרידה, אשת גרישה"), ("родилась в Невеле","was born in Nevel","נולדה בנוול"), ("база социального страхования США","US Social Security index","מאגר הביטוח הלאומי של ארה״ב"), E+"istochniki.html#ssa-numident"),
 ("s", EI, (1993,7,15), "ns", EP+"frida", ("Фрида, жена Гриши","Frida, wife of Grisha","פרידה, אשת גרישה"), ("умерла в Нью-Йорке","died in New York","נפטרה בניו יורק"), ("дерево «Осьмак Web Site», MyHeritage","family tree “Осьмак Web Site”, MyHeritage","אילן היוחסין «Осьмак Web Site», MyHeritage"), EP+"frida"),
 ("r", EI, (1888,1,9), "?", EP+"solomon", ("Соломон Эйсурович","Solomon Eisurovich","סולומון אייסורוביץ׳"), ("родился","was born","נולד"), PLATE, E+"dokumenty/nadgrobiya.html"),
 ("s", EI, (1937,7,14), "ns", EP+"solomon", ("Соломон Эйсурович","Solomon Eisurovich","סולומון אייסורוביץ׳"), ("умер","died","נפטר"), PLATE, E+"dokumenty/nadgrobiya.html"),
 ("r", EI, (1911,4,30), "?", EP+"anna-solomonovna", ("Анна, дочь Соломона","Anna, daughter of Solomon","אנה, בתו של סולומון"), ("родилась","was born","נולדה"), ("дерево «Осьмак Web Site», MyHeritage","family tree “Осьмак Web Site”, MyHeritage","אילן היוחסין «Осьмак Web Site», MyHeritage"), E+"solomon.html#analiz"),
 ("r", EI, (1915,3,17), "os", EP+"leopold", ("Леопольд, сын Соломона","Leopold, son of Solomon","ליאופולד, בנו של סולומון"), ("родился в Феодосии","was born in Feodosia","נולד בפאודוסיה"), METR, E+"istochniki.html#metrika-1915-feodosiya"),
 ("s", EI, (1992,2,20), "ns", EP+"leopold", ("Леопольд, сын Соломона","Leopold, son of Solomon","ליאופולד, בנו של סולומון"), ("умер в Москве","died in Moscow","נפטר במוסקבה"), ("дерево «Осьмак Web Site», MyHeritage","family tree “Осьмак Web Site”, MyHeritage","אילן היוחסין «Осьмак Web Site», MyHeritage"), E+"solomon.html#analiz"),
 ("r", EI, (1917,11,28), "?", EP+"galina-kuznetsova", ("Галина Кузнецова, жена Леопольда","Galina Kuznetsova, wife of Leopold","גלינה קוזנצובה, אשת ליאופולד"), ("родилась в Москве","was born in Moscow","נולדה במוסקבה"), ("дерево «Осьмак Web Site», MyHeritage","family tree “Осьмак Web Site”, MyHeritage","אילן היוחסין «Осьмак Web Site», MyHeritage"), E+"solomon.html#analiz"),
 ("s", EI, (1991,9,26), "ns", EP+"galina-kuznetsova", ("Галина Кузнецова, жена Леопольда","Galina Kuznetsova, wife of Leopold","גלינה קוזנצובה, אשת ליאופולד"), ("умерла в Москве","died in Moscow","נפטרה במוסקבה"), ("дерево «Осьмак Web Site», MyHeritage","family tree “Осьмак Web Site”, MyHeritage","אילן היוחסין «Осьмак Web Site», MyHeritage"), E+"solomon.html#analiz"),
 ("s", EI, (2014,3,2), "ns", EP+"galina-lp", ("Галина Лабинская, жена Александра","Galina Labinskaya, wife of Aleksandr","גלינה לבינסקיה, אשת אלכסנדר"), ("умерла","died","נפטרה"), ("дерево Family Budnitski, MyHeritage","family tree Family Budnitski, MyHeritage","אילן היוחסין Family Budnitski, MyHeritage"), EP+"galina-lp"),
 ("s", EI, (2006,5,10), "ns", EP+"aleksandr-labinskiy", ("Александр Лабинский, внук Леопольда","Aleksandr Labinsky, grandson of Leopold","אלכסנדר לבינסקי, נכדו של ליאופולד"), ("умер в Москве","died in Moscow","נפטר במוסקבה"), NET, E+"solomon.html#analiz"),
 ("e", EI, (1939,12,19), "ns", EP+"izrail", ("Израиль Эйсурович","Izrail Eisurovich","ישראל אייסורוביץ׳"), ("арестован","arrested","נעצר"), ("справка по делу","case summary","תמצית התיק"), E+"dokumenty/spravka-1939-baku.html"),
 ("r", EI, (1897,11,23), "?", EP+"evgeniya", ("Евгения Захаровна, жена Израиля","Evgenia Zakharovna, wife of Izrail","יבגניה זכרובנה, אשת ישראל"), ("родилась","was born","נולדה"), PLATE, E+"dokumenty/nadgrobiya.html"),
 ("s", EI, (1963,2,24), "ns", EP+"evgeniya", ("Евгения Захаровна, жена Израиля","Evgenia Zakharovna, wife of Izrail","יבגניה זכרובנה, אשת ישראל"), ("умерла","died","נפטרה"), PLATE, E+"dokumenty/nadgrobiya.html"),
 ("e", EI, (1946,3,18), "ns", EP+"aleksandr", ("Александр, сын Израиля","Aleksandr, son of Izrail","אלכסנדר, בנו של ישראל"), ("арестован; потом лагерь в Воркуте","arrested; later in a camp in Vorkuta","נעצר; אחר כך היה במחנה בוורקוטה"), ("источники","sources","מקורות"), E+"istochniki.html#aleksandr-1946"),
 ("s", EI, (2013,10,9), "ns", EP+"raisa-balcheva", ("Раиса Бальчева, жена Александра, сына Давида","Raisa Balcheva, wife of Aleksandr, son of David","ראיסה בלצ׳בה, אשת אלכסנדר בן דוד"), ("умерла","died","נפטרה"), NET, E+"david.html#analiz"),
 ("r", EI, (1910,7,15), "?", EP+"lida-feldman", ("Лидия Фельдман, дочь Анны","Lidia Feldman, daughter of Anna","לידיה פלדמן, בתה של אנה"), ("родилась в Севастополе","was born in Sevastopol","נולדה בסבסטופול"), CARD, EP+"lida-feldman"),
 ("s", EI, (1985,10,6), "ns", EP+"lida-feldman", ("Лидия Фельдман, дочь Анны","Lidia Feldman, daughter of Anna","לידיה פלדמן, בתה של אנה"), ("умерла в Москве","died in Moscow","נפטרה במוסקבה"), CARD, EP+"lida-feldman"),
 ("r", EI, (1911,5,12), "os", EP+"sasha-feldman", ("Александр Фельдман, сын Анны","Aleksandr Feldman, son of Anna","אלכסנדר פלדמן, בנה של אנה"), ("родился в Симферополе","was born in Simferopol","נולד בסימפרופול"), METR, EP+"sasha-feldman"),
 ("r", EI, (1914,1,12), "os", EP+"benya-feldman", ("Виктор Фельдман, сын Анны","Viktor Feldman, son of Anna","ויקטור פלדמן, בנה של אנה"), ("родился в Симферополе","was born in Simferopol","נולד בסימפרופול"), METR, EP+"benya-feldman"),
 ("r", EI, (1904,9,17), "?", EP+"sergey-myagkov", ("Сергей Мягков, муж Лидии Фельдман","Sergey Myagkov, husband of Lidia Feldman","סרגיי מיאגקוב, בעלה של לידיה פלדמן"), ("родился в Козлове","was born in Kozlov","נולד בקוזלוב"), CARD, EP+"sergey-myagkov"),
 ("b", EI, (1934,8,23), "ns", EP+"lida-feldman", ("Лидия Фельдман","Lidia Feldman","לידיה פלדמן"), ('и <a href="%ssergey-myagkov">Сергей Мягков</a> поженились в Москве' % EP,'and <a href="%ssergey-myagkov">Sergey Myagkov</a> were married in Moscow' % EP,'ו<a href="%ssergey-myagkov">סרגיי מיאגקוב</a> נישאו במוסקבה' % EP), CARD, EP+"sergey-myagkov"),
 ("s", EI, (1993,12,23), "ns", EP+"sergey-myagkov", ("Сергей Мягков, муж Лидии Фельдман","Sergey Myagkov, husband of Lidia Feldman","סרגיי מיאגקוב, בעלה של לידיה פלדמן"), ("умер","died","נפטר"), CARD, EP+"sergey-myagkov"),
 ("r", EI, (1938,9,11), "ns", EP+"boris-myagkov", ("Борис Мягков","Boris Myagkov","בוריס מיאגקוב"), ("родился в Перове","was born in Perovo","נולד בפרובו"), CARD, EP+"boris-myagkov"),
 ("s", EI, (2023,6,30), "ns", EP+"aleksandr-lp", ("Александр, сын Леопольда Эйсуровича","Aleksandr, son of Leopold Eisurovich","אלכסנדר, בנו של ליאופולד אייסורוביץ׳"), ("умер","died","נפטר"), ("страница памяти","memorial page","דף זיכרון"), "https://memorycode.ru/page/93657110"),
 ("s", EI, (2003,1,11), "ns", EP+"boris-myagkov", ("Борис Мягков","Boris Myagkov","בוריס מיאגקוב"), ("умер","died","נפטר"), CARD, EP+"boris-myagkov"),
 ("r", EI, (1880,5,5), "?", EP+"aaron-moiseevich", ("Аарон Эйсурович из Вильны","Aaron Eisurovich of Vilna","אהרון אייסורוביץ׳ מווילנה"), ("родился в Мелитополе","was born in Melitopol","נולד במליטופול"), ("заявление на паспорт","passport application","בקשה לדרכון"), EP+"aaron-moiseevich"),
 ("r", EI, (1917,9,11), "?", EP+"gershon-aaron", ("Гершон, сын Аарона","Gershon, son of Aaron","גרשון, בנו של אהרון"), ("родился в Гомеле","was born in Gomel","נולד בהומל"), ("заявление на паспорт","passport application","בקשה לדרכון"), EP+"gershon-aaron"),
 ("s", EI, (1938,3,21), "ns", EP+"gershon-aaron", ("Гершон, сын Аарона","Gershon, son of Aaron","גרשון, בנו של אהרון"), ("умер в Вильне, студентом","died in Vilna, still a student","נפטר בווילנה, בעודו סטודנט"), ("запись о смерти","death record","רישום הפטירה"), EP+"gershon-aaron"),
 ("s", EI, (1941,11,15), "ns", EP+"ester-aaron", ("Эстер (Эмма), жена Аарона","Ester (Emma), wife of Aaron","אסתר (אמה), אשת אהרון"), ("погибла в Вороново","was killed in Voronovo","נרצחה בוורונובו"), ("Яд Вашем","Yad Vashem","יד ושם"), E+"istochniki.html#vilna-aaron"),
 ("s", EI, (1944,7,5), "ns", EP+"eva-aaron", ("Ева, дочь Аарона","Eva, daughter of Aaron","אווה, בתו של אהרון"), ("погибла в Вильне, в лагере HKP; в том же месяце погиб и её муж Леон Шелубский","was killed in Vilna, in the HKP camp; her husband Leon Shelubsky was killed the same month","נרצחה בווילנה, במחנה HKP; באותו חודש נרצח גם בעלה, לאון שלובסקי"), ("Яд Вашем","Yad Vashem","יד ושם"), E+"istochniki.html#vilna-aaron"),
 ("s", BOTH, (1957,9,30), "ns", EP+"slava", ("Слава Корец (Эйсурович)","Slava Korets (Eisurovich)","סלבה קורץ (אייסורוביץ׳)"), ("умерла в Воронеже","died in Voronezh","נפטרה בוורונז׳"), ("из сети, источник уточняется; год есть и на надгробии","family tree; the year is also on the gravestone","אילן היוחסין; השנה מופיעה גם על המצבה"), E+"slava.html#analiz"),
 ("s", KO, (1964,3,8), "ns", KP+"avram", ("Аврам-Ицко Корец","Avram-Itsko Korets","אברם־איצקו קורץ"), ("умер и похоронен в Воронеже","died and is buried in Voronezh","נפטר ונקבר בוורונז׳"), NET, E+"slava.html#analiz"),
 ("s", BOTH, (1985,12,7), "ns", KP+"tatiana", ("Татьяна, дочь Аврама-Ицко и Славы","Tatiana, daughter of Avram-Itsko and Slava","טטיאנה, בתם של אברם־איצקו וסלבה"), ("умерла","died","נפטרה"), NET, E+"slava.html#analiz"),
 ("r", BOTH, (1908,10,12), "ns", KP+"moisey", ("Моисей Корец","Moisey Korets","מויסיי קורץ"), ("родился в Севастополе","was born in Sevastopol","נולד בסבסטופול"), LIFE, MK+"pages/%D0%B6%D0%B8%D0%B7%D0%BD%D1%8C.html"),
 ("e", BOTH, (1935,11,28), "ns", KP+"moisey", ("Моисей Корец","Moisey Korets","מויסיי קורץ"), ("арестован в первый раз","arrested for the first time","נעצר בפעם הראשונה"), LIFE, MK+"pages/%D0%B6%D0%B8%D0%B7%D0%BD%D1%8C.html"),
 ("e", BOTH, (1938,4,27), "ns", KP+"moisey", ("Моисей Корец","Moisey Korets","מויסיי קורץ"), ("арестован вместе с Ландау и Юрием Румером","arrested together with Landau and Yuri Rumer","נעצר יחד עם לנדאו ויורי רומר"), LIFE, MK+"pages/%D0%B6%D0%B8%D0%B7%D0%BD%D1%8C.html"),
 ("e", BOTH, (1939,11,25), "ns", KP+"moisey", ("Моисей Корец","Moisey Korets","מויסיי קורץ"), ("приговорён к десяти годам лагеря","sentenced to ten years in the camps","נידון לעשר שנות מחנה"), LIFE, MK+"pages/%D0%B6%D0%B8%D0%B7%D0%BD%D1%8C.html"),
 ("s", BOTH, (1984,2,19), "ns", KP+"moisey", ("Моисей Корец","Moisey Korets","מויסיי קורץ"), ("умер в Москве","died in Moscow","נפטר במוסקבה"), LIFE, MK+"pages/%D0%B6%D0%B8%D0%B7%D0%BD%D1%8C.html"),
 ("s", BOTH, (2020,4,6), "ns", EP+"ester-korets", ("Эстер Корец (Кройзер)","Ester Korets (Kroyzer)","אסתר קורץ (קרויזר)"), ("умерла в Иерусалиме","died in Jerusalem","נפטרה בירושלים"), ("список 7 апреля 2020 года","list of 7 April 2020","רשימה מ־7 באפריל 2020"), "https://www.newsru.co.il/health/07apr2020/minz_il_106.html"),
 ("e", KO, (1852,2,27), "os", KP+"gershko", ("Гершко Корец","Gershko Korets","גרשקו קורץ"), ("и его семья перечислены из мещан в купцы","and his family were moved from townspeople to merchants","ומשפחתו הועברו ממעמד העירונים למעמד הסוחרים"), ("указ","decree","צו"), "../documents/ukaz-1852.html"),
 ("r", KO, (1866,6,1), "os", KP+"itsko-leyba", ("Ицко, вероятно, сын Лейбы и Кейлы,","Itsko, probably a son of Leyba and Keila,","איצקו, סביר להניח בנם של לייבה וקיילה,"), ("родился в Умани","was born in Uman","נולד באומן"), METR, KP+"itsko-leyba"),
 ("r", KO, (1859, 2, 21), "os", KP+"avrum-yankel", ("Аврум-Лейб, сын Янкеля","Avrum-Leyb, son of Yankel","אברום־לייב, בנו של יענקל"), ("родился в Соколовке","was born in Sokolovka","נולד בסוקולובקה"), METR, KP+"avrum-yankel"),
 ("r", KO, (1859, 11, 10), "os", KP+"dobresh", ("Добреш, дочь Элюкима","Dobresh, daughter of Elyukim","דוברש, בתו של אליוקים"), ("родилась в Соколовке","was born in Sokolovka","נולדה בסוקולובקה"), METR, KP+"dobresh"),
 ("s", KO, (1901, 4, 18), "os", KP+"moyshe", ("Мойше Корецкий, сын Янкеля","Moyshe Koretsky, son of Yankel","מוישה קורצקי, בנו של יענקל"), ("умер в Одессе","died in Odessa","נפטר באודסה"), METR, KP+"skan-moyshe-1901"),
 ("r", KO, (1898, 12, 5), "os", KP+"iosif-duvid", ("Иосиф, сын Дувида","Iosif, son of Duvid","יוסף, בנו של דוד"), ("родился в Умани","was born in Uman","נולד באומן"), METR, KP+"iosif-duvid"),
 ("s", KO, (1899, 11, 1), "os", KP+"iosif-duvid", ("Иосиф, сын Дувида","Iosif, son of Duvid","יוסף, בנו של דוד"), ("умер в Одессе, одиннадцати месяцев","died in Odessa, aged eleven months","נפטר באודסה, בן אחד־עשר חודשים"), METR, KP+"skan-iosif-1899"),
 ("s", KO, (1845, 7, 26), "os", KP+"pesya-rivka", ("Песя-Ривка, дочь Лейбы","Pesya-Rivka, daughter of Leyba","פסיה־ריבקה, בתו של לייבה"), ("умерла в Умани, полутора лет","died in Uman, aged a year and a half","נפטרה באומן, בת שנה וחצי"), METR, KP+"pesya-rivka"),
 ("r", KO, (1880, 2, 14), "os", KP+"yankel-srul", ("Янкель, сын Сруля","Yankel, son of Srul","יענקל, בנו של סרול"), ("родился в Маньковке","was born in Mankovka","נולד במנקובקה"), METR, KP+"yankel-srul"),
 ("r", KO, (1885, 1, 16), "os", KP+"mikhail-yankel", ("Михаил, сын Янкеля","Mikhail, son of Yankel","מיכאיל, בנו של יענקל"), ("родился в Умани","was born in Uman","נולד באומן"), METR, KP+"mikhail-yankel"),
 ("r", KO, (1898, 12, 5), "os", KP+"duvid-leyba", ("Иосиф, сын Дувида","Iosif, son of Duvid","יוסף, בנו של דוד"), ("родился в Умани","was born in Uman","נולד באומן"), METR, KP+"duvid-leyba"),
 ("s", KO, (1900, 3, 22), "os", KP+"sura", ("Сура Немировская, сестра Гитли","Sura Nemirovskaya, sister of Gitlya","סורה נמירובסקיה, אחותה של גיטלה"), ("умерла в Одессе","died in Odessa","נפטרה באודסה"), METR, KP+"sura"),
 ("r", KO, (1900, 10, 29), "os", KP+"duvid-leyba", ("Григорий, сын Дувида","Grigory, son of Duvid","גרגורי, בנו של דוד"), ("родился в Одессе","was born in Odessa","נולד באודסה"), METR, KP+"duvid-leyba"),
 ("r", KO, (1903, 1, 27), "os", KP+"duvid-leyba", ("Любовь, дочь Дувида","Lyubov, daughter of Duvid","ליובוב, בתו של דוד"), ("родилась в Одессе","was born in Odessa","נולדה באודסה"), METR, KP+"duvid-leyba"),
 ("r", KO, (1914, 1, 23), "os", KP+"noyakh", ("Добрыш, дочь Нояха","Dobrysh, daughter of Noyakh","דובריש, בתו של נוח"), ("родилась в Умани","was born in Uman","נולדה באומן"), METR, KP+"noyakh"),
 ("r", KO, (1909,1,9), "?", KP+"isaak", ("Исаак, сын Нехемии","Isaac, son of Nekhemia","איסאק, בנו של נחמיה"), ("родился в Буках","was born in Buki","נולד בבוקי"), NET, K+"vetvi/drugie.html#liniya-gershko"),
 ("s", KO, (1996,7,11), "ns", KP+"isaak", ("Исаак, сын Нехемии","Isaac, son of Nekhemia","איסאק, בנו של נחמיה"), ("умер во Львове","died in Lvov","נפטר בלבוב"), NET, K+"vetvi/drugie.html#liniya-gershko"),
 ("r", KO, (1915,6,17), "?", KP+"anna", ("Анна, дочь Нехемии","Anna, daughter of Nekhemia","אנה, בתו של נחמיה"), ("родилась в Буках","was born in Buki","נולדה בבוקי"), NET, K+"vetvi/drugie.html#liniya-gershko"),
 ("s", KO, (1920,11,11), "ns", KP+"sura-gdal", ("Сура, жена Гдаля из Хижны","Sura, wife of Gdal of Khizhna","סורה, אשת גדל מחיז׳נה"), ("убита в погроме в Буках; день — видимо","killed in the pogrom in Buki; the day is “apparently”","נרצחה בפוגרום בבוקי; היום – כנראה"), ("«Свиток резни»","“Scroll of Slaughter”","«מגילת הטבח»"), KP+"sura-buki"),
 ("s", KO, (1919,6,15), "ns", KP+"elyukim-gdal", ("Элиоким, сын Гдаля","Eliokim, son of Gdal","אליוקים, בנו של גדל"), ("убит в погроме в Дубове","killed in the pogrom in Dubovo","נרצח בפוגרום בדובובו"), ("«Свиток резни»","“Scroll of Slaughter”","«מגילת הטבח»"), KP+"elyukim-gdal"),
 ("s", KO, (1919,8,6), "ns", KP+"gdal-moshko", ("Гдаль Корецкий и его жена Гися","Gdal Koretsky and his wife Gisya","גדל קורצקי ואשתו גיסיה"), ("убиты в погроме в Дубове 6–8 августа","killed in the pogrom in Dubovo, 6–8 August","נרצחו בפוגרום בדובובו, 6–8 באוגוסט"), ("книга Файгенберг","Faygenberg’s book","ספרה של פייגנברג"), K+"gedaliy-dubovo.html"),
 ("s", KO, (1943,4,6), "ns", KP+"lazar-turkot", ("Лазарь Туркот, видимо, сын Фейги","Lazar Turkot, apparently Feiga’s son","לזר טורקוט, כנראה בנה של פייגה"), ("умер в госпитале в Сталинграде","died in a hospital in Stalingrad","נפטר בבית חולים בסטלינגרד"), ("карточка госпиталя","hospital card","כרטיס בית החולים"), "https://pamyat-naroda.ru/heroes/memorial-chelovek_kartoteka_memorial1910579268/"),
 ("r", FL, (1888,2,9), "os", "../fleitman/persony.html#mikhail", ("Хаим Флейтман","Khaim Fleitman","חיים פלייטמן"), ("родился в Петербурге","was born in Petersburg","נולד בפטרבורג"), METR, F+"xaim"),
 ("r", FL, (1890,1,25), "os", "../fleitman/persony.html#abram", ("Абрам Флейтман","Abram Fleitman","אברם פלייטמן"), ("родился в Петербурге","was born in Petersburg","נולד בפטרבורג"), METR, F+"abram"),
 ("r", FL, (1892,12,20), "os", "../fleitman/persony.html#yakov", ("Яков Флейтман","Yakov Fleitman","יעקב פלייטמן"), ("родился в Петербурге","was born in Petersburg","נולד בפטרבורג"), METR, F+"yakov"),
 ("r", FL, (1903,1,11), "os", "../fleitman/persony.html#david", ("Давид Флейтман","David Fleitman","דוד פלייטמן"), ("родился в Петербурге","was born in Petersburg","נולד בפטרבורג"), METR, F+"david"),
 ("r", FL, (1894,10,2), "os", "../fleitman/persony.html#sara", ("Сара, дочь Авигдора Флейтмана","Sara, daughter of Avigdor Fleitman","שרה, בתו של אביגדור פלייטמן"), ("родилась в Петербурге","was born in Petersburg","נולדה בפטרבורג"), METR, F+"avigdor"),
 ("b", FL, (1904,1,22), "os", "../fleitman/persony.html#evgeniya", ("Хиена Флейтман","Khiena Fleitman","חיינה פלייטמן"), ("и Давид Фролов поженились в Петербурге","and David Frolov were married in Petersburg","ודוד פרולוב נישאו בפטרבורג"), METR, F+"hiena"),
 ("s", FL, (1938,5,21), "ns", "../fleitman/persony.html#ilya", ("Илья (Эли) Флейтман","Ilya (Eli) Fleitman","איליה (אלי) פלייטמן"), ("умер в Ленинграде","died in Leningrad","נפטר בלנינגרד"), STONE, "../fleitman/istochniki.html#plita-ilya"),
 ("s", FL, (1938,10,12), "ns", "../fleitman/persony.html#dora", ("Дора (Добра) Флейтман, жена Ильи","Dora (Dobra) Fleitman, wife of Ilya","דורה (דוברה) פלייטמן, אשת איליה"), ("умерла в Ленинграде","died in Leningrad","נפטרה בלנינגרד"), STONE, "../fleitman/istochniki.html#plita-ilya"),
 ("e", FL, (1942,7,14), "ns", "../fleitman/persony.html#david", ("Давид Флейтман","David Fleitman","דוד פלייטמן"), ("пропал без вести на фронте; день смерти неизвестен","went missing at the front; the day of his death is unknown","נעדר בחזית; יום מותו אינו ידוע"), ("военный учёт","army records","רישום צבאי"), "../fleitman/istochniki.html#david-voyna"),
 ("s", FL, (1969,5,31), "ns", "../fleitman/persony.html#olga", ("Ольга (Голда) Флейтман, жена Абрама","Olga (Golda) Fleitman, wife of Abram","אולגה (גולדה) פלייטמן, אשת אברם"), ("умерла","died","נפטרה"), NET, "../fleitman/persony.html#olga-2"),
 ("r", DR, (1905,12,19), "os", "../dreiden/persony.html#simon", ("Симон Дрейден","Simon Dreiden","סימון דריידן"), ("родился в Петербурге","was born in Petersburg","נולד בפטרבורג"), METR, "../dreiden/persony.html#simon-1"),
 ("s", DR, (1991,12,4), "ns", "../dreiden/persony.html#simon", ("Симон Дрейден","Simon Dreiden","סימון דריידן"), ("умер в Москве","died in Moscow","נפטר במוסקבה"), ("карточка","entry","כרטיס"), "../dreiden/persony.html#simon"),
 ("r", DR, (1910,4,14), "os", "../dreiden/persony.html#aleksandr", ("Александр Дрейден","Aleksandr Dreiden","אלכסנדר דריידן"), ("родился в Петербурге","was born in Petersburg","נולד בפטרבורג"), METR, "../dreiden/persony.html#aleksandr-1"),
 ("b", DR+" "+FL, (1905,2,24), "os", "../dreiden/persony.html#sofya", ("Софья Флейтман","Sofya Fleitman","סופיה פלייטמן"), ("и Давид Дрейден поженились в Петербурге","and David Dreiden were married in Petersburg","ודוד דריידן נישאו בפטרבורג"), ("приглашение","invitation","ההזמנה"), "../dreiden/persony.html#sofya-5"),
 ("s", DR, (1971,9,23), "ns", "../dreiden/persony.html#grigoriy", ("Григорий Дрейден","Grigory Dreiden","גריגורי דריידן"), ("умер в Ленинграде","died in Leningrad","נפטר בלנינגרד"), STONE, "https://gravlov.com/person/94529"),
 ("s", DR+" "+MI, (1972,5,11), "ns", "../dreiden/persony.html#bella", ("Белла Миникес, жена Григория","Bella Minikes, wife of Grigory","בלה מיניקס, אשת גריגורי"), ("умерла в Ленинграде","died in Leningrad","נפטרה בלנינגרד"), STONE, "https://gravlov.com/person/94529"),
 ("r", DR, (1930,6,5), "ns", "../dreiden/persony.html#vladimir", ("Владимир Дрейден","Vladimir Dreiden","ולדימיר דריידן"), ("родился в Ленинграде","was born in Leningrad","נולד בלנינגרד"), STONE, "https://gravlov.com/person/94529"),
 ("s", DR, (2005,2,16), "ns", "../dreiden/persony.html#vladimir", ("Владимир Дрейден","Vladimir Dreiden","ולדימיר דריידן"), ("умер в Петербурге","died in Petersburg","נפטר בפטרבורג"), STONE, "https://gravlov.com/person/94529"),
 ("r", DR, (1941,9,14), "ns", "../dreiden/persony.html#sergey", ("Сергей Дрейден","Sergey Dreiden","סרגיי דריידן"), ("родился в Новосибирске","was born in Novosibirsk","נולד בנובוסיבירסק"), ("карточка","entry","כרטיס"), "../dreiden/persony.html#sergey"),
 ("r", TZ, (1926,4,23), "ns", "../tsitsevich/persony.html#anna", ("Анна Цицевич","Anna Tsitsevich","אנה ציצביץ׳"), ("родилась","was born","נולדה"), LORE, "../tsitsevich/persony.html#anna-2"),
 ("s", TZ, (1974,8,22), "ns", "../tsitsevich/persony.html#anna", ("Анна Цицевич","Anna Tsitsevich","אנה ציצביץ׳"), ("умерла в Уфе","died in Ufa","נפטרה באופה"), LORE, "../tsitsevich/persony.html#anna-2"),
 ("r", TZ + " " + GE, (1929,4,26), "ns", "../tsitsevich/persony.html#lidiya", ("Лидия Гельман, урождённая Цицевич","Lidia Gelman, née Tsitsevich","לידיה גלמן, לבית ציצביץ׳"), ("родилась в Витебске","was born in Vitebsk","נולדה בוויטבסק"), LORE, "../tsitsevich/persony.html#lidiya-3"),
 ("s", TZ + " " + GE, (2024,5,28), "ns", "../tsitsevich/persony.html#lidiya", ("Лидия Гельман, урождённая Цицевич","Lidia Gelman, née Tsitsevich","לידיה גלמן, לבית ציצביץ׳"), ("умерла в Израиле","died in Israel","נפטרה בישראל"), LORE, "../tsitsevich/persony.html#lidiya-3"),
 ("s", SA, (1942,11,5), "ns", "../sabgir/persony.html#motke", ("Мотке (Макс) Сабгир","Motke (Max) Sabgir","מוטקה (מקס) סבגיר"), ("погиб на войне у хутора Репище","was killed in the war near Repishche","נהרג במלחמה ליד רפישצ׳ה"), ("извещение","notice of death","הודעה"), "../sabgir/istochniki.html#motke-doc"),
 ("s", SA, (1944,7,14), "ns", "../sabgir/persony.html#naum", ("Наум Сабгир","Naum Sabgir","נחום סבגיר"), ("погиб на войне в Литве","was killed in the war in Lithuania","נהרג במלחמה בליטא"), ("военные документы","war records","מסמכי מלחמה"), "../sabgir/istochniki.html#naum-doc"),
 ("r", GE, (1925,8,25), "ns", "../gelman/persony.html#anatoliy", ("Анатолий (Кальман) Гельман","Anatoly (Kalman) Gelman","אנטולי (קלמן) גלמן"), ("родился в Умани","was born in Uman","נולד באומן"), LORE, "../gelman/persony.html#anatoliy-1"),
 ("s", GE, (2015,10,16), "ns", "../gelman/persony.html#anatoliy", ("Анатолий (Кальман) Гельман","Anatoly (Kalman) Gelman","אנטולי (קלמן) גלמן"), ("умер в Израиле","died in Israel","נפטר בישראל"), LORE, "../gelman/persony.html#anatoliy-1"),
 ("s", ST, (1827,11,19), "ns", "../strashun/persony.html#yeguda-zaretser", ("Йегуда Зарецер, брат Давида Страшуна","Yeguda Zaretser, brother of David Strashun","יהודה זרצר, אחי דוד שטראשון"), ("умер в Иерусалиме","died in Jerusalem","נפטר בירושלים"), ("Маггид, «Ир Вильна», 1900","Maggid, “Ir Vilna”, 1900","מגיד, «עיר ווילנא», 1900"), "../strashun/istochniki.html#maggid-190"),
 ("s", ST, (1831,7,28), "os", "../strashun/persony.html#khene", ("Яков Страшун, муж Хене","Yakov Strashun, husband of Khene","יעקב שטראשון, בעלה של הנה"), ("умер в Вильне","died in Vilna","נפטר בווילנה"), ("Маггид, «Ир Вильна», 1900","Maggid, “Ir Vilna”, 1900","מגיד, «עיר ווילנא», 1900"), "../strashun/istochniki.html#maggid-72"),
 ("s", ST, (1828,2,21), "os", "../strashun/persony.html#david", ("Двора, жена Давида Страшуна","Dvora, wife of David Strashun","דבורה, אשת דוד שטראשון"), ("умерла","died","נפטרה"), ("Маггид, «Ир Вильна», 1900","Maggid, “Ir Vilna”, 1900","מגיד, «עיר ווילנא», 1900"), "../strashun/istochniki.html#maggid-250-3"),
 ("s", ST, (1842,9,22), "os", "../strashun/persony.html#david", ("Давид Страшун","David Strashun","דוד שטראשון"), ("умер в Вильне","died in Vilna","נפטר בווילנה"), METR, "../strashun/istochniki.html#smert-david-1842"),
 ("s", ST, (1870,2,2), "os", "../strashun/persony.html#khaim", ("Хаим Страшун, сын Давида","Khaim Strashun, son of David","חיים שטראשון, בנו של דוד"), ("умер в Вильне","died in Vilna","נפטר בווילנה"), METR, "../strashun/istochniki.html#smert-khaim-1870"),
 ("s", ST, (1889,12,17), "os", "../strashun/persony.html#shimel", ("Шимель Страшун","Shimel Strashun","שימל שטראשון"), ("умер в Вильне","died in Vilna","נפטר בווילנה"), METR, "../strashun/istochniki.html#smert-shimel-1889"),
 ("b", ST, (1873,3,20), "os", "../strashun/persony.html#gesel", ("Гесел Страшун","Gesel Strashun","הסל שטראשון"), ("и Фейга Виденберг поженились в Вильне","and Feiga Videnberg were married in Vilna","ופייגה וידנברג נישאו בווילנה"), METR, "../strashun/istochniki.html#brak-1873"),
 ("r", ST, (1876,2,21), "os", "../strashun/persony.html#khaim-geselevich", ("Хаим Страшун, сын Гесела","Khaim Strashun, son of Gesel","חיים שטראשון, בנו של הסל"), ("родился в Вильне","was born in Vilna","נולד בווילנה"), METR, "../strashun/istochniki.html#rozhdenie-khaim-1876"),
 ("r", ST, (1880,12,13), "os", "../strashun/persony.html#malka", ("Малка Страшун","Malka Strashun","מלכה שטראשון"), ("родилась в Вильне","was born in Vilna","נולדה בווילנה"), LSIG, "../strashun/istochniki.html#litvaksig"),
 ("b", MI+" "+ST, (1896,12,27), "os", "../minikes/persony.html#itsko", ("Ицко Миникес","Itsko Minikes","איצקו מיניקס"), ("и Лея Страшун поженились в Вильне","and Leya Strashun were married in Vilna","ולאה שטראשון נישאו בווילנה"), METR, "../minikes/istochniki.html#brak-1896"),
 ("b", ST, (1926,10,9), "ns", "../strashun/persony.html#saul", ("Саул Страшун","Saul Strashun","שאול שטראשון"), ("и Либа Кац поженились в Вильне","and Liba Kats were married in Vilna","וליבה כץ נישאו בווילנה"), ("родословная А. Ойзермана","A. Oyzerman’s genealogy","אילן היוחסין של א. אויזרמן"), "../strashun/istochniki.html#oyzerman"),
 ("s", ST, (1920,8,23), "ns", "../strashun/persony.html#feiga", ("Фейга Страшун","Feiga Strashun","פייגה שטראשון"), ("умерла в Вильне","died in Vilna","נפטרה בווילנה"), LSIG, "../strashun/istochniki.html#litvaksig"),
]
# Еврейские даты, записанные в самих документах: (день, месяц от тишрея)
CHECK = {(1901,4,18): (12,"8"), (1899,11,1): (11,"3"), (1870,2,2): (13,"6a"), (1873,3,20): (4,"7"), (1889,12,17): (6,"4"), (1896,12,27): (5,"5"), (1905,2,24): (2,"6b"), (1943,4,6): (1,"7"), (1919,6,15): (17,"9"), (1900,3,22): (5,"7"), (1902,11,15): (28,"2"), (1904,9,4): (8,"1"), (1911,5,12): (27,"8"), (1914,1,12): (27,"4"), (1938,3,21): (18,"6b"),
         (1888,2,9): (9,"6"), (1890,1,25): (16,"5"), (1892,12,20): (13,"4"), (1903,1,11): (25,"4"), (1894,10,2): (14,"1"), (1904,1,22): (18,"5"),
         (1974,8,22): (4,"12"), (2015,10,16): (3,"2"), (1905,12,19): (4,"4"), (1910,4,14): (18,"7"), (2020,4,6): (12,"7")}
DICT = '<a href="../eisurowicz/istochniki.html#ukazatel">%s</a>'
BORIS = ("Видимо, это старый стиль: 23 ноября записано уже в Берне в 1904 году, по российским бумагам, а " + DICT % "американский словарь" + " называет 6 декабря, то есть 23 ноября плюс 13 дней. Против: год в словаре другой, 1882. Если стиль новый — 1 кислева.",
         "Apparently this is Old Style: 23 November is already written in Bern in 1904, from Russian papers, and an " + DICT % "American dictionary" + " gives 6 December, that is, 23 November plus 13 days. Against: the dictionary has a different year, 1882. If New Style: 1 Kislev.",
         "כנראה זהו הלוח הישן: 23 בנובמבר נרשם כבר בברן ב־1904, לפי מסמכים רוסיים, ו" + DICT % "לקסיקון אמריקני" + " נוקב ב־6 בדצמבר, כלומר 23 בנובמבר ועוד 13 ימים. נגד: השנה בלקסיקון אחרת, 1882. אם זה הלוח החדש: א׳ בכסלו.")

RU = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
EN = "January February March April May June July August September October November December".split()
HE = "ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר".split()
# месяцы от тишрея; 6 — адар обычного года, 6a и 6b — адар I и II високосного
MONTHS = {
 "1": ("тишрея","Tishrei","תשרי"), "2": ("хешвана","Cheshvan","חשוון"), "3": ("кислева","Kislev","כסלו"), "4": ("тевета","Tevet","טבת"),
 "5": ("швата","Shevat","שבט"), "6": ("адара","Adar","אדר"), "6a": ("адара I","Adar I","אדר א׳"), "6b": ("адара II","Adar II","אדר ב׳"),
 "7": ("нисана","Nisan","ניסן"), "8": ("ияра","Iyar","אייר"), "9": ("сивана","Sivan","סיוון"), "10": ("таммуза","Tammuz","תמוז"),
 "11": ("ава","Av","אב"), "12": ("элула","Elul","אלול")}
HEADS = {"1": "Тишрей", "2": "Хешван", "3": "Кислев", "4": "Тевет", "5": "Шват", "6": "Адар", "7": "Нисан", "8": "Ияр", "9": "Сиван", "10": "Таммуз", "11": "Ав", "12": "Элул"}


def leap(y): return (7 * y + 1) % 19 < 7
def elapsed(y):
    m = (235 * y - 234) // 19
    d = 29 * m + (12084 + 13753 * m) // 25920
    return d + 1 if 3 * (d + 1) % 7 < 3 else d
def new_year(y):
    a, b, c = elapsed(y - 1), elapsed(y), elapsed(y + 1)
    return -1373427 + b + (2 if c - b == 356 else 1 if b - a == 382 else 0)
def lengths(y):
    n = new_year(y + 1) - new_year(y)
    adar = [("6a", 30), ("6b", 29)] if leap(y) else [("6", 29)]
    return [("1", 30), ("2", 30 if n % 10 == 5 else 29), ("3", 29 if n % 10 == 3 else 30), ("4", 29), ("5", 30)] + adar + \
           [("7", 30), ("8", 29), ("9", 30), ("10", 29), ("11", 30), ("12", 29)]
def hebrew(rd):
    y = (rd + 1373427) * 98496 // 35975351 + 2
    while new_year(y) > rd: y -= 1
    n = rd - new_year(y)
    for m, size in lengths(y):
        if n < size: return n + 1, m, y
        n -= size


def rd_of(ymd):
    import datetime
    return datetime.date(*ymd).toordinal()
def shift(ymd): return 12 if ymd < (1900, 3, 1) else 13
def heb_num(n):
    s = {15: "טו", 16: "טז"}.get(n) or ["", "י", "כ", "ל"][n // 10] + ["", "א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט"][n % 10]
    return s + "׳" if len(s) == 1 else s[0] + "״" + s[1]
def hdate(d, m):
    r, e, h = MONTHS[m]
    return f"{d} {r}", f"{d} {e}", f"{heb_num(d)} ב{h}"
def spans(t): return "".join(f'<span class="l-{l}">{x}</span>' for l, x in zip(("ru", "en", "he"), t))


def civil(ymd, style):
    import datetime
    y, m, d = ymd
    if style != "os":
        return f"{d} {RU[m-1]} {y} года", f"{d} {EN[m-1]} {y}", f"{d} ב{HE[m-1]} {y}"
    n = datetime.date(*ymd) + datetime.timedelta(shift(ymd))
    if n.year != y:
        return (f"{d} {RU[m-1]} {y} года ({n.day} {RU[n.month-1]} {n.year} года по новому стилю)",
                f"{d} {EN[m-1]} {y} ({n.day} {EN[n.month-1]} {n.year} New Style)",
                f"{d} ב{HE[m-1]} {y} ({n.day} ב{HE[n.month-1]} {n.year} לפי הלוח החדש)")
    return (f"{d} {RU[m-1]} ({n.day} {RU[n.month-1]} по новому стилю) {n.year} года",
            f"{d} {EN[m-1]} ({n.day} {EN[n.month-1]} New Style) {n.year}",
            f"{d} ב{HE[m-1]} ({n.day} ב{HE[n.month-1]} לפי הלוח החדש) {n.year}")


def row(r):
    kind, fam, ymd, style, href, name, text, src, shref = r
    d, m, _ = hebrew(rd_of(ymd) + (shift(ymd) if style == "os" else 0))
    assert (d, m) == CHECK.get(ymd, (d, m)), (name[0], d, m, CHECK[ymd])
    note = ""
    if style == "?":
        alt = hdate(*hebrew(rd_of(ymd) + shift(ymd))[:2])
        note = '<p class="person-meta">' + spans((
            f"По новому или старому стилю дан день, источник не говорит. Если по старому — {alt[0]}.",
            f"The source does not say whether the day is New or Old Style. If Old Style: {alt[1]}.",
            f"המקור אינו מציין אם היום לפי הלוח החדש או הישן. אם לפי הישן: {alt[2]}.")) + "</p>"
    if ymd == (1938, 5, 21):
        note = '<p class="person-meta">' + spans(("На иврите на плите стоит другой день, 10 ияра.", "The Hebrew on the stone gives another day, 10 Iyar.", "בעברית על המצבה כתוב יום אחר, י׳ באייר.")) + "</p>"
    if ymd == (1881, 11, 23):
        note = '<p class="person-meta">' + spans(BORIS) + "</p>"
    ext = ' target="_blank" rel="noopener"' if shref.startswith("http") else ""
    c = civil(ymd, style)
    line = spans(tuple(f'<a href="{href}">{n.rstrip(",")}</a>{"," if n.endswith(",") else ""} {t if (n.endswith(",") or t.startswith(("и ", "and ", "ו")) or kind == "b") else "— " + t}' for n, t in zip(name, text)))
    meta = spans(tuple(f'{x} · <a href="{shref}"{ext}>{s}</a>' for x, s in zip(c, src)))
    order = list(MONTHS).index(m), d, ymd
    html = f'''        <li data-kind="{kind}" data-fam="{fam}" data-m="{m}" data-d="{d}">
          <span class="hd">{spans(hdate(d, m))}</span>
          <div><p>{line}</p><p class="person-meta">{meta}</p>{note}<p class="person-meta next" hidden></p></div>
        </li>'''
    return order, m.rstrip("ab"), html


def main():
    rows = sorted(row(r) for r in ROWS)
    out = []
    for key, head in HEADS.items():
        mine = [h for _, m, h in rows if m == key]
        if mine:
            out.append(f'      <section class="month"><h3 id="m{key}">{spans((head, MONTHS[key][1], MONTHS[key][2]))}</h3>\n      <ul class="dates">\n' + "\n".join(mine) + "\n      </ul></section>")
    with open(PAGE, encoding="utf-8") as fh:
        s = fh.read()
    s, n = re.subn(r"(<!-- даты: начало -->\n).*?( *<!-- даты: конец -->)", lambda m: m[1] + "\n".join(out) + "\n" + m[2], s, flags=re.S)
    assert n == 1
    with open(PAGE, "w", encoding="utf-8") as fh:
        fh.write(s)
    print(f"Дат: {len(rows)}")


if __name__ == "__main__":
    main()
