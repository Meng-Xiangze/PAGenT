export function disconnectedMessage(zh:boolean):string {
 return zh?'连接已断开。默认配置运行 python PAGenT.py。自定义配置请使用终端显示的重开命令，此页会自动重连。':'Connection lost. For default settings, run python PAGenT.py. For custom settings, use the restart command shown in the terminal. This page will reconnect automatically.';
}

/** Short, actionable messages for the main interface. Raw service details can
 * contain implementation data and are not presented as conversation text. */
export function friendlyError(error:unknown,zh:boolean):string{
 const text=String(error instanceof Error?error.message:error||'');
 if(/more than two formal unpaired electrons in one connected component|real connected polymer species exceeds two formal unpaired electrons/i.test(text))return zh?'真实续链后同一连通结构超过两个形式未配对电子，当前模型不能表示。':'The real continuation would give one connected structure more than two formal unpaired electrons, which this model cannot represent.';
 if(/drawing proposal has changed|this drawing proposal has changed/i.test(text))return zh?'建议图已变化，请重新查看后再操作。':'The proposed drawing changed. Review it again before continuing.';
 if(/drawing has changed|latest drawing/i.test(text))return zh?'绘图已变化，请按当前绘图重新请求建议。':'The drawing changed. Request a new suggestion from the current drawing.';
 if(/already running|task is running/i.test(text))return zh?'本轮仍在处理，请等待完成或先停止。':'This turn is still running. Wait for it to finish or stop it first.';
 if(/archived/i.test(text))return zh?'请先恢复已归档的对话。':'Restore this archived conversation first.';
 if(/draw between 1 and 150 atoms/i.test(text))return zh?'请绘制 1 至 150 个原子。':'Draw between 1 and 150 atoms.';
 if(/unsupported (?:drawn )?element\s*:\s*R\b/i.test(text))return zh?'续链端点未能正确读取。请关闭并重新打开绘图，再保存结构。':'A continuation endpoint could not be read. Close and reopen the drawing, then save the structure.';
 if(/editor atom records differ from the drawing/i.test(text))return zh?'画布与保存的结构没有同步。请重新打开绘图后再保存。':'The canvas and saved structure are out of sync. Reopen the drawing before saving.';
 if(/invalid continuation ports/i.test(text))return zh?'续链连接引用了已移除的端点。请在“结构与连接设置”中重新配对。':'A continuation refers to an endpoint that was removed. Update the pairs in Structure & connection settings.';
 if(/valence|hydrogen count|hydrogens.*inconsistent/i.test(text))return zh?'请检查绘图中的化学键、氢数和电荷。':'Check the bonds, hydrogens and charges in the drawing.';
 if(/api.?key|authentication|unauthori[sz]ed|\b401\b/i.test(text))return zh?'模型连接未通过验证，请检查模型设置。':'Model authentication failed. Check the model settings.';
 if(/rate.?limit|too many requests|\b429\b/i.test(text))return zh?'模型请求过于频繁，请稍后重试。':'The model is receiving too many requests. Try again later.';
 if(/time.?out|timed out/i.test(text))return zh?'等待时间过长，请检查连接后重试。':'The request timed out. Check the connection and retry.';
 if(/failed to fetch|networkerror|network error|connection (?:refused|reset|failed)/i.test(text))return zh?'无法连接服务，请检查连接后重试。':'Could not connect to the service. Check the connection and retry.';
 return zh?'操作未完成，请检查输入和连接后重试。':'The operation did not finish. Check your input and connection, then retry.';
}
