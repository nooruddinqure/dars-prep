"""Example: a 4-slide mudarris deck (Surah al-Asr) showing how a lesson script uses the kit.
Copy this into a lesson's 03_build and replace the content.
usage: python example_dars.py <out.pptx>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, '..', 'pptx_kit'))
sys.path.insert(0, KIT)
import lib
from comp import *

REF = os.path.normpath(os.path.join(KIT, '..', 'theme', 'reference_theme.pptx'))
SEC = 'سورۃ العصر'


def slides(d):
    T_title(d, 'نمونہ درس', 'بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّحِيْمِ',
            'سورۃ العصر', 'نجات کی چار شرائط',
            'سورۃ نمبر 103 — مکی — 3 آیات', '')

    # opening hadith (only if the user chose it)
    T_ayah_table(d, 'فضیلتِ تعلیمِ قرآن', 'حدیثِ نبوی ﷺ', [
        ('خَيْرُكُمْ', 'تم میں سب سے بہتر'),
        ('مَنْ تَعَلَّمَ الْقُرْآنَ', 'وہ ہے جو قرآن سیکھے'),
        ('وَعَلَّمَهُ', 'اور اسے سکھائے'),
    ], 'صحیح بخاری: 5027', ar_size=36, tr_size=34)

    T_ayah_table(d, SEC, 'آیات 1 تا 3', [
        ('وَالْعَصْرِ', 'قسم ہے زمانے کی'),
        ('اِنَّ الْاِنْسَانَ لَفِيْ خُسْرٍ', 'یقیناً انسان خسارے میں ہے'),
        ('اِلَّا الَّذِيْنَ اٰمَنُوْا', 'سوائے ان کے جو ایمان لائے'),
        ('وَعَمِلُوا الصّٰلِحٰتِ', 'اور نیک عمل کیے'),
        ('وَتَوَاصَوْا بِالْحَقِّ', 'اور ایک دوسرے کو حق کی تلقین کی'),
        ('وَتَوَاصَوْا بِالصَّبْرِ', 'اور ایک دوسرے کو صبر کی تلقین کی'),
    ], 'العصر: 1–3', ar_size=36, tr_size=34)

    T_grid(d, SEC, 'نجات کی چار شرائط', [
        dict(head='ایمان', hl=True),
        dict(head='عملِ صالح'),
        dict(head='تواصی بالحق'),
        dict(head='تواصی بالصبر'),
    ], cols=2, head_size=40, num=False)


if __name__ == '__main__':
    out = sys.argv[1]
    d = lib.Deck(REF, animate=False)
    slides(d)
    d.save(out)
    print(len(d.slides), 'slides ->', out)
