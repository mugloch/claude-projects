# Email to German critics – to-do

## Before the email

- Get the master recordings.
- Update the web page to use the master recordings instead of the MP3 versions.
- Add a button on the web page to download the PDF.
- Add a button on the web page to download a zip of the full-quality files, for people who won't get the email.

## The email (requested by Marco)

- Marco will send a template email and the target email addresses.
- Adapt the template.
- Include a link to the files in the email.
- Put the critics in BCC.
- CC Marco.

## Hosting the audio

Avoid streaming WAVs from Google Drive. Share links open a preview page, large files trigger a virus-scan warning that breaks playback, and Drive can block files many people open at once.

- WAV is about 10 MB per minute, roughly ten times a decent MP3, so it stutters on slow connections.
- Stream a high-quality MP3, or FLAC for lossless, from your own web hosting.
- Put the full WAV masters in the downloadable zip.
- For cloud hosting, use proper storage such as Cloudflare R2 or Amazon S3.

## Uploading large files to IONOS

The 50 MB limit is probably only the browser uploader. Upload the WAVs and zip over SFTP instead, using a free program such as FileZilla.

- Check that your IONOS package includes SFTP access.
- Alternative: IONOS Object Storage, which takes single files up to about 5 GB.
