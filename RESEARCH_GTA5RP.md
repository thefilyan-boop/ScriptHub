# Отбор открытых AHK для GTA 5RP

Проверено 9 ноября 2026 года. Под GTA 5RP здесь понимается именно проект
gta5rp.com. Название «GTA RP» в другом репозитории само по себе не доказывает
совместимость с ним. Отсутствие жалоб в пустом разделе Issues не означает,
что скрипт надёжен.

| Кандидат | Плюсы | Минусы и отзывы | Решение |
|---|---|---|---|
| [SpeakTimer-GTA5RP](https://github.com/FluffyBarbara/SpeakTimer-GTA5RP) | Таймеры откатов полезны именно GTA 5RP; отсчёт не требует ввода в игру | [Issues](https://github.com/FluffyBarbara/SpeakTimer-GTA5RP/issues) пусты, пользовательских проверок мало; [лицензия](https://github.com/FluffyBarbara/SpeakTimer-GTA5RP/blob/main/LICENSE) запрещает коммерческое использование и производные работы без согласия, несмотря на заголовок MIT | Исходный AHK не переносить. Реализовать независимо настраиваемый таймер без чужого кода и списка длительностей |
| [GTA-5-RP-AHK-Automation](https://github.com/zackmoyal/GTA-5-RP-AHK-Automation) | Несколько рабочих сценариев; настоящая [MIT лицензия](https://github.com/zackmoyal/GTA-5-RP-AHK-Automation/blob/main/LICENSE) | [Металлоискатель](https://github.com/zackmoyal/GTA-5-RP-AHK-Automation/blob/main/metaldetecting.ahk) привязан к процессу FiveM, а не подтверждённому GTA 5RP; [Issues](https://github.com/zackmoyal/GTA-5-RP-AHK-Automation/issues) пусты, отзывов по работе на gta5rp.com нет | Не добавлять |
| [gtav-online-ahk](https://github.com/2called-chaos/gtav-online-ahk) | Большой набор функций; MIT лицензия | Создан для GTA Online; в [комментариях](https://github.com/2called-chaos/gtav-online-ahk/issues/28) сообщают, что клавиши не работают в Enhanced, и есть [жалоба на Windows-клавишу](https://github.com/2called-chaos/gtav-online-ahk/issues/19) | Не добавлять |
| [Roleplaying-Menu](https://github.com/Bassna/Roleplaying-Menu) | Настраиваемые фразы; удобная группировка | Использует процесс FiveM; [GPL-3.0](https://github.com/Bassna/Roleplaying-Menu/blob/main/LICENSE) требует отдельной проверки условий распространения; [Issues](https://github.com/Bassna/Roleplaying-Menu/issues) пусты | Не добавлять |

Новый модуль «Таймеры откатов» реализован самостоятельно. Он хранит настройки
в `%APPDATA%/ScriptHub/cooldowns.json`, не использует клавиатурные хуки и
не делает предположений о текущих откатах сервера. Внутриигровая проверка ему
не нужна, но актуальную длительность каждого действия должен указать игрок.
