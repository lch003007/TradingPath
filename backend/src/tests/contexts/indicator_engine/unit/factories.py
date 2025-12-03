"""
factories.py - 測試工廠類別
使用 factory_boy 建立測試資料
"""

import factory
from datetime import date, datetime
from src.contexts.indicator_engine.domain.entities.technical_indicator import TechnicalIndicator
from src.contexts.indicator_engine.domain.entities.derived_field import DerivedField
from src.contexts.indicator_engine.domain.entities.dynamic_field import DynamicField
from src.contexts.indicator_engine.domain.entities.value_objects import IndicatorCacheKey, DerivedFieldExpression


class TechnicalIndicatorFactory(factory.Factory):
    """TechnicalIndicator 實體工廠"""
    class Meta:
        model = TechnicalIndicator
    
    id = factory.Sequence(lambda n: n)
    name = "SMA"
    parameters = factory.LazyFunction(lambda: {"period": 20})
    value = factory.Faker('pyfloat', min_value=0, max_value=1000)
    computed_at = factory.LazyFunction(datetime.utcnow)
    
    @classmethod
    def create_with_name(cls, name: str, **kwargs):
        """建立指定名稱的技術指標"""
        return cls(name=name, **kwargs)
    
    @classmethod
    def create_with_parameters(cls, parameters: dict, **kwargs):
        """建立指定參數的技術指標"""
        return cls(parameters=parameters, **kwargs)
    
    @classmethod
    def create_with_value(cls, value: float, **kwargs):
        """建立指定值的技術指標"""
        return cls(value=value, **kwargs)


class DerivedFieldFactory(factory.Factory):
    """DerivedField 實體工廠"""
    class Meta:
        model = DerivedField
    
    id = factory.Sequence(lambda n: n)
    name = "price_change_ratio"
    expression = "close / open - 1"
    value = factory.Faker('pyfloat', min_value=-1, max_value=1)
    computed_at = factory.LazyFunction(datetime.utcnow)
    
    @classmethod
    def create_with_name(cls, name: str, **kwargs):
        """建立指定名稱的衍生欄位"""
        return cls(name=name, **kwargs)
    
    @classmethod
    def create_with_expression(cls, expression: str, **kwargs):
        """建立指定表達式的衍生欄位"""
        return cls(expression=expression, **kwargs)
    
    @classmethod
    def create_with_value(cls, value: float, **kwargs):
        """建立指定值的衍生欄位"""
        return cls(value=value, **kwargs)


class DynamicFieldFactory(factory.Factory):
    """DynamicField 實體工廠"""
    class Meta:
        model = DynamicField
    
    id = factory.Sequence(lambda n: n)
    backtest_id = factory.Sequence(lambda n: f"backtest_{n:04d}")
    symbol = "AAPL"
    date = factory.LazyFunction(lambda: date.today())
    field_name = "position_size"
    value = factory.Faker('pyfloat', min_value=0, max_value=100)
    
    @classmethod
    def create_with_backtest_id(cls, backtest_id: str, **kwargs):
        """建立指定回測 ID 的動態欄位"""
        return cls(backtest_id=backtest_id, **kwargs)
    
    @classmethod
    def create_with_symbol(cls, symbol: str, **kwargs):
        """建立指定股票代碼的動態欄位"""
        return cls(symbol=symbol, **kwargs)
    
    @classmethod
    def create_with_field_name(cls, field_name: str, **kwargs):
        """建立指定欄位名稱的動態欄位"""
        return cls(field_name=field_name, **kwargs)
    
    @classmethod
    def create_with_value(cls, value: float, **kwargs):
        """建立指定值的動態欄位"""
        return cls(value=value, **kwargs)


class IndicatorCacheKeyFactory(factory.Factory):
    """IndicatorCacheKey 值物件工廠"""
    class Meta:
        model = IndicatorCacheKey
    
    symbol = "AAPL"
    date = factory.LazyFunction(lambda: date.today())
    indicator_name = "SMA"
    params_hash = "abc123"
    
    @classmethod
    def create_with_symbol(cls, symbol: str, **kwargs):
        """建立指定股票代碼的 cache key"""
        return cls(symbol=symbol, **kwargs)
    
    @classmethod
    def create_with_indicator_name(cls, indicator_name: str, **kwargs):
        """建立指定指標名稱的 cache key"""
        return cls(indicator_name=indicator_name, **kwargs)


class DerivedFieldExpressionFactory(factory.Factory):
    """DerivedFieldExpression 值物件工廠"""
    class Meta:
        model = DerivedFieldExpression
    
    raw = "close / open - 1"
    
    @classmethod
    def create_with_expression(cls, expression: str, **kwargs):
        """建立指定表達式的值物件"""
        return cls(raw=expression, **kwargs)




