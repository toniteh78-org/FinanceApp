"""Тестовете живеят в 31.12.2026, 12:00: записите в тях са от декември и на 1-во число падаха, без приложението да е счупено.
run.py слага тази папка в PYTHONPATH. Важи и за Python, и за страницата; тест, който сам нагласи часовника, си остава със своя."""
import datetime as _d, sys

_R, _D = _d.datetime, _d.date
_shift = _R(2026, 12, 31, 12, 0) - _R.now()


class datetime(_R):
    @classmethod
    def now(cls, tz=None):
        n = _R.now(tz) + _shift
        return cls(n.year, n.month, n.day, n.hour, n.minute, n.second, n.microsecond, n.tzinfo)

    @classmethod
    def today(cls):
        return cls.now()

    @classmethod
    def utcnow(cls):
        return cls.now(_d.timezone.utc).replace(tzinfo=None)


class date(_D):
    @classmethod
    def today(cls):
        n = _R.now() + _shift
        return cls(n.year, n.month, n.day)


class _Hook:
    """След зареждане на playwright: всяка нова страница тръгва с този часовник"""
    def find_spec(self, name, path=None, target=None):
        if name != 'playwright.sync_api':
            return None
        sys.meta_path.remove(self)
        import importlib.util
        spec = importlib.util.find_spec(name)
        load = spec.loader.exec_module

        def run(mod):
            load(mod)
            for c in (mod.BrowserContext, mod.Browser):
                old = c.new_page

                def new_page(self, *a, _old=old, **k):
                    p = _old(self, *a, **k)
                    p.clock.set_system_time(datetime.now())
                    return p
                c.new_page = new_page
            _d.datetime, _d.date = datetime, date
        spec.loader.exec_module = run
        return spec


sys.meta_path.insert(0, _Hook())
