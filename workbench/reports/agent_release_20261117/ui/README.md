# Workbench visual and browser acceptance / 工作台界面验收

> Historical previous-runtime receipt: delivery runtime changed after these observations. Current-source fresh-clone GUI recovery is pending. / 历史旧源码回执：本记录后运行时已更新；当前源码的新鲜副本 GUI 恢复复验待完成。

The tests used a separate local data directory. Existing user sessions were preserved. Synthetic UI fixtures cover state presentation only; the PMMA request below was submitted through the real browser interface.

独立目录验收，保留原用户会话。状态展示使用明确的界面夹具；PMMA 一句话请求通过实际网页提交。

The actual browser task completed with **4 model requests**, zero tool errors, one replayed pathway, two physical chemical steps and zero photon absorptions. It called task construction, real search and path inspection; no confirmation button or additional parsing turn was required.

实际网页任务使用 **4 次模型请求**，工具错误为零；找到一条已回放路径、两个化学步骤、零吸光。模型自主调用建任务、真实搜索及路径核对，无需重复确认。

- Desktop new study and blank canvas
- Proposal adoption then use: zero API calls, no search
- Unpaired continuation saves draft and keeps editor open
- Error is retained beside confirmed structure
- Archive disables operations; restore reenables them
- Chinese/English UI and language persistence after refresh
- Busy editor inert; message and use controls disabled
- Stop-and-save completes and editor becomes usable
- Disconnect banner; content retained; reconnect clears banner
- 390×844 workspace and editor; footer visible
- 1280×720 editor; footer visible
- Actual browser request → hidden worker → model tools → real PMMA search → replay → final reply
- Actual search history and mixture network rendered
- 300/600 dpi PNG, editable SVG, bilingual ZIP and print page

The 600-dpi PNG is the current network image at 4252 × 4209 pixels; the separate 300-dpi download is a fixture path image at 2126 × 3917 pixels. SVG retained editable vectors. The bilingual ZIP contains 34 files; SVG XML was parsed, and private session/model context files were absent. The print page was opened by its recorded local URL because the in-app browser did not surface the new-window request.

![Real PMMA task](real-pmma-workspace.jpg)

![Mobile editor](mobile-drawing.jpg)

[Machine receipt](ui_receipt.json) · [Actual bilingual handoff](PMMA_UI_HANDOFF.zip)
