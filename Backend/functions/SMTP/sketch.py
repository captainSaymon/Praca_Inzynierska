html = """\
<!doctype html>
<html lang="pl">
  <body style="margin:0;padding:24px;background-color:#f4f6f8;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,sans-serif;color:#111827;">
    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:520px;margin:0 auto;background:#ffffff;border-radius:12px;border:1px solid #e5e7eb;overflow:hidden;">
      <tr>
        <td style="padding:20px 28px;background:#111827;color:#ffffff;">
          <div style="font-size:16px;font-weight:700;letter-spacing:0.2px;">MovieCheck</div>
        </td>
      </tr>
      <tr>
        <td style="padding:28px;">
          <h1 style="margin:0 0 12px;font-size:20px;line-height:1.3;color:#111827;">Potwierdź swój adres e-mail</h1>
          <p style="margin:0 0 20px;font-size:15px;line-height:1.5;color:#4b5563;">
            Wpisz poniższy kod w aplikacji, aby dokończyć rejestrację konta:
          </p>
          <div style="margin:0 0 20px;padding:16px;text-align:center;background:#f3f4f6;border:1px dashed #9ca3af;border-radius:10px;">
            <span style="font-size:32px;font-weight:700;letter-spacing:8px;color:#111827;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;">{code}</span>
          </div>
          <p style="margin:0 0 16px;font-size:14px;line-height:1.5;color:#374151;">
            Kod jest ważny przez <strong>{OTP_TIME} s</strong>.
          </p>
        </td>
      </tr>
    </table>
  </body>
</html>
"""