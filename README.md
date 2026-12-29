# MRI Scanner AI

Streamlit tabanlı MRI görüntüleyici ve yerel Ollama sohbet asistanı. Eğitim ve araştırma prototipidir. Gerçek MRI cihazını kontrol etmez ve klinik tanı amacıyla doğrulanmamıştır.

## Özellikler

- Sentetik demo görüntüsü ve kare seçimi
- PNG, JPEG ve gri tonlu DICOM görüntü yükleme
- Yoğunluk aralığı ayarı
- Ollama ile Türkçe sohbet
- İsteğe bağlı görüntü modeliyle seçili karenin gönderilmesi

## Windows kurulumu

Python 3.11+ ve Ollama kurulu olmalıdır. PowerShell'de proje klasöründe çalıştırın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:3b
ollama serve
```

Ollama zaten çalışıyorsa `ollama serve` komutunu yeniden çalıştırmanız gerekmez. Başka bir terminalde uygulamayı başlatın.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Görüntü modeli kullanmak için örneğin `ollama pull gemma3:4b` çalıştırıp arayüzde görüntü modelini etkinleştirin. Model adı ve Ollama adresi yan panelden değiştirilebilir.

## Veri ve kapsam

Hasta verisi yüklemeyin. Görüntü modu seçili karenin PNG halini, soruyu ve sohbet geçmişini yapılandırılan Ollama adresine gönderir. Metin modu yalnızca sohbeti gönderir. Görüntü modeli çıktıları klinik olarak güvenilir kabul edilmemelidir.

DICOM desteği tek dosya ve çok kareli gri tonlu verilerle sınırlıdır. Ayrı dosyalardan oluşan seriler ve ek piksel çözücü gerektiren sıkıştırılmış dosyalar desteklenmeyebilir.

## Test

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```
