// Avoid blob: navigation in the Android WebView. Meet the native app's
// download listener at a single-use, same-origin HTTP ticket instead.
export async function mobileDownloadUrl(blob:Blob,filename:string,fetcher:typeof fetch=fetch):Promise<string>{
 const receipt=await fetcher('/_mobile_download',{
  method:'POST',
  headers:{'Content-Type':blob.type||'application/octet-stream','X-Pagent-Filename':encodeURIComponent(filename)},
  body:blob
 });
 if(!receipt.ok)throw Error(await receipt.text());
 const {download_url}=await receipt.json();
 if(typeof download_url!=='string'||!/^\/_mobile_download\/[a-f0-9]{48}$/.test(download_url))throw Error('Invalid download ticket.');
 return download_url;
}
