/* 第三案換圖開關：圖放進 img/ 之後，把檔名加進這一行，遊戲就改用新圖。沒加的先用代替圖，不會壞。
   可以加的名稱：'parcel', 'lab3', 'oven', 'csam', 'lid', 'form', 'dusk', 'kid'。'form2' 是 form 裁掉窗戶的版本，給 10-4 用；'lab3off' 是 lab3 關機後的版本，給 7-2 用 */
const NEW_ART = ['parcel', 'lab3', 'lab3off', 'oven', 'csam', 'form', 'form2', 'dusk', 'kid', 'lid'];
if (typeof module !== 'undefined') module.exports = { NEW_ART };
