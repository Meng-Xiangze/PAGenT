"""API-only configuration; unchanged saved keys remain encrypted."""
import os,tkinter as tk
from tkinter import ttk,messagebox
from .connection import public_settings,save,settings_path
class SavedSecret:
 """Saved secrets are represented by a mask; unchanged masks are never saved as keys."""
 def __init__(self,parent,saved):
  self.value=tk.StringVar(value='********' if saved else '');self.dirty=False
  self.value.trace_add('write',self.changed)
  self.entry=ttk.Entry(parent,textvariable=self.value,show='●')
  self.entry.bind('<FocusIn>',lambda event:self.entry.selection_range(0,tk.END))
 def changed(self,*args):self.dirty=True
 def submitted(self):return self.value.get() if self.dirty else ''
 def saved(self,present):
  self.value.set('********' if present else '');self.dirty=False

def main():
 c=public_settings();root=tk.Tk();root.title('Polymer Mechanism Agent — 模型API');f=ttk.Frame(root,padding=20);f.pack(fill='both',expand=True);values={}
 for row,name in enumerate(('base_url','api_format','model','reasoning_effort')):
  ttk.Label(f,text=name).grid(row=row,column=0,sticky='w',pady=8);v=tk.StringVar(value=c[name]);values[name]=v;ttk.Entry(f,textvariable=v,width=48).grid(row=row,column=1,pady=8)
 thinking=tk.BooleanVar(value=c['thinking']);ttk.Checkbutton(f,text='思考模式',variable=thinking).grid(row=4,column=1,sticky='w')
 saved=settings_path().with_name('api_key.dpapi').exists() or bool(os.environ.get('DEEPSEEK_API_KEY'));ttk.Label(f,text='API key（已保存）' if saved else 'API key').grid(row=5,column=0);key=SavedSecret(f,saved);key.entry.grid(row=5,column=1,sticky='ew',pady=8)
 def submit():
  try:
   save({**{k:v.get() for k,v in values.items()},'thinking':thinking.get()},key.submitted());key.saved(True);messagebox.showinfo('保存','已保存模型配置。')
  except Exception as exc:messagebox.showerror('保存失败',str(exc))
 ttk.Button(f,text='保存',command=submit).grid(row=6,column=1,pady=12);root.mainloop()
